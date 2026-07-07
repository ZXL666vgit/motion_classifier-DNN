#ifndef __PWM_H
#define __PWM_H

#include "main.h"

// 初始化PWM（由CubeMX生成的MX_TIM3_Init已经做了，这里只是启动）
void PWM_Init(void);

// 设置风扇转速
// speed: 0~100, 0表示停止, 100表示全速
void Set_Fan_Speed(uint8_t speed);

// 获取当前转速 (0~100)
uint8_t Get_Fan_Speed(void);

#endif
