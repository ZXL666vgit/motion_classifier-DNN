#ifndef __GESTURE_H
#define __GESTURE_H

#include "main.h"

void Gesture_Init(int16_t ax,int16_t ay);
void Gesture_Update(int16_t ax, int16_t ay);
void Gesture_Process(void);

#endif

