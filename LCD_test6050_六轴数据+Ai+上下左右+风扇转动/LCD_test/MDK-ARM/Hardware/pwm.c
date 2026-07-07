#include "pwm.h"
#include "tim.h"      // CubeMX生成的htim3
#include "gpio.h"     // CubeMX生成的FAN_AIN1等引脚定义

static uint8_t current_speed = 0;

// 电机方向枚举
typedef enum
{
    FAN_STOP = 0,
    FAN_FORWARD,
    FAN_REVERSE
} FanDirection_t;

static void Set_Fan_Direction(FanDirection_t dir)
{
    switch(dir)
    {
        case FAN_STOP:
            HAL_GPIO_WritePin(FAN_AIN1_GPIO_Port, FAN_AIN1_Pin, GPIO_PIN_RESET);
            HAL_GPIO_WritePin(FAN_AIN2_GPIO_Port, FAN_AIN2_Pin, GPIO_PIN_RESET);
            break;
        case FAN_FORWARD:
            HAL_GPIO_WritePin(FAN_AIN1_GPIO_Port, FAN_AIN1_Pin, GPIO_PIN_SET);
            HAL_GPIO_WritePin(FAN_AIN2_GPIO_Port, FAN_AIN2_Pin, GPIO_PIN_RESET);
            break;
        case FAN_REVERSE:
            HAL_GPIO_WritePin(FAN_AIN1_GPIO_Port, FAN_AIN1_Pin, GPIO_PIN_RESET);
            HAL_GPIO_WritePin(FAN_AIN2_GPIO_Port, FAN_AIN2_Pin, GPIO_PIN_SET);
            break;
    }
}

void PWM_Init(void)
{
    // 使能TB6612（STBY拉高）
    HAL_GPIO_WritePin(FAN_STBY_GPIO_Port, FAN_STBY_Pin, GPIO_PIN_SET);
    
    // 初始方向为停止
    Set_Fan_Direction(FAN_STOP);
    
    // 启动PWM
    HAL_TIM_PWM_Start(&htim3, TIM_CHANNEL_3);
    
    // 初始占空比0%
    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_3, 0);
}

void Set_Fan_Speed(uint8_t speed)
{
    if(speed > 100) speed = 100;
    
    current_speed = speed;
    
    // 计算比较值（ARR=1000）
    uint32_t compare = speed * 10;
    __HAL_TIM_SET_COMPARE(&htim3, TIM_CHANNEL_3, compare);
    
    // 根据速度控制方向
    if(speed > 0)
    {
        Set_Fan_Direction(FAN_FORWARD);
    }
    else
    {
        Set_Fan_Direction(FAN_STOP);
    }
}

uint8_t Get_Fan_Speed(void)
{
    return current_speed;
}
