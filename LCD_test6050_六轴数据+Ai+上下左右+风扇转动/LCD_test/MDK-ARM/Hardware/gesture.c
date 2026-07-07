#include "gesture.h"
#include "lcd.h"
#include "pwm.h"
#include <stdio.h>

//================= 参数 =================
#define THRESHOLD_ENTER   1500   // 进入阈值
#define THRESHOLD_EXIT    300    // 退出阈值（防抖）
#define FILTER_SIZE       5      // 滑动平均窗口大小
#define MAX_FAN_SPEED     60     // 最大风扇速度（%），可调40-70
#define SPEED_STEP        10     // 每次加减的步长（%）

//================= 状态机 =================
typedef enum
{
    GESTURE_IDLE = 0,
    GESTURE_WAIT_RELEASE
} GestureState;

//================= 全局变量 =================
static int16_t ax_offset = 0;
static int16_t ay_offset = 0;

static int16_t ax_buf[FILTER_SIZE];
static uint8_t buf_index = 0;

static GestureState state = GESTURE_IDLE;

//================= 滑动平均滤波 =================
static int16_t Filter(int16_t input)
{
    ax_buf[buf_index++] = input;
    if(buf_index >= FILTER_SIZE) buf_index = 0;

    int32_t sum = 0;
    for(int i=0;i<FILTER_SIZE;i++)
        sum += ax_buf[i];

    return sum / FILTER_SIZE;
}

//================= 初始化 =================
void Gesture_Init(int16_t ax, int16_t ay)
{
    ax_offset = ax;
    ay_offset = ay;
    
    for(int i=0;i<FILTER_SIZE;i++)
        ax_buf[i] = ax;

    state = GESTURE_IDLE;
    
    // 初始化PWM（风扇停转）
    PWM_Init();
}

//================= 更新数据 =================
static int16_t ax_filtered = 0;
static int16_t ay_filtered = 0;

void Gesture_Update(int16_t ax, int16_t ay)
{
    ax_filtered = Filter(ax);
    ay_filtered = Filter(ay);
}

//================= 主处理 =================
void Gesture_Process(void)
{
    int16_t diff_x = ax_filtered - ax_offset;
    int16_t diff_y = ay_filtered - ay_offset;
    uint8_t current_speed = Get_Fan_Speed();
    uint8_t new_speed = current_speed;
    char buf[32];

    switch(state)
    {
        case GESTURE_IDLE:
            
            // ===== 向左：加速（每次+10%，不超过MAX） =====
            if(diff_x > THRESHOLD_ENTER)
            {
                new_speed = current_speed + SPEED_STEP;
                if(new_speed > MAX_FAN_SPEED) new_speed = MAX_FAN_SPEED;
                Set_Fan_Speed(new_speed);
                
                sprintf(buf, "LEFT ACC->%d%%", new_speed);
                LCD_ShowString(0,160,200,16,16,(uint8_t*)buf);
                printf("RIGHT ACC, Speed=%d\r\n", new_speed);
                state = GESTURE_WAIT_RELEASE;
            }
            // ===== 向右：减速（每次-10%） =====
            else if(diff_x < -THRESHOLD_ENTER)
            {
                if(current_speed >= SPEED_STEP)
                    new_speed = current_speed - SPEED_STEP;
                else
                    new_speed = 0;
                Set_Fan_Speed(new_speed);
                
                sprintf(buf, "RIGHT DEC->%d%%", new_speed);
                LCD_ShowString(0,160,200,16,16,(uint8_t*)buf);
                printf("LEFT DEC, Speed=%d\r\n", new_speed);
                state = GESTURE_WAIT_RELEASE;
            }
            // ===== 向下：停止 =====
            else if(diff_y > THRESHOLD_ENTER)
            {
                Set_Fan_Speed(0);
                LCD_ShowString(0,180,200,16,16,"DOWN STOP");
                printf("DOWN STOP, Speed=0\r\n");
                state = GESTURE_WAIT_RELEASE;
            }
            // ===== 向上：全速（但限制为MAX） =====
            else if(diff_y < -THRESHOLD_ENTER)
            {
                Set_Fan_Speed(MAX_FAN_SPEED);
                sprintf(buf, "UP MAX->%d%%", MAX_FAN_SPEED);
                LCD_ShowString(0,180,200,16,16,(uint8_t*)buf);
                printf("UP MAX, Speed=%d\r\n", MAX_FAN_SPEED);
                state = GESTURE_WAIT_RELEASE;
            }
            break;

        case GESTURE_WAIT_RELEASE:
            // 回中才允许下一次
            if(diff_x < THRESHOLD_EXIT && diff_x > -THRESHOLD_EXIT &&
               diff_y < THRESHOLD_EXIT && diff_y > -THRESHOLD_EXIT)
            {
                state = GESTURE_IDLE;
            }
            break;

        default:
            state = GESTURE_IDLE;
            break;
    }
}
