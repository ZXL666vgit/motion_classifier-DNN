/**
  ******************************************************************************
  * @file    direction_dnn_data_params.h
  * @author  AST Embedded Analytics Research Platform
  * @date    2026-07-06T15:36:12+0800
  * @brief   AI Tool Automatic Code Generator for Embedded NN computing
  ******************************************************************************
  * Copyright (c) 2026 STMicroelectronics.
  * All rights reserved.
  *
  * This software is licensed under terms that can be found in the LICENSE file
  * in the root directory of this software component.
  * If no LICENSE file comes with this software, it is provided AS-IS.
  ******************************************************************************
  */

#ifndef DIRECTION_DNN_DATA_PARAMS_H
#define DIRECTION_DNN_DATA_PARAMS_H

#include "ai_platform.h"

/*
#define AI_DIRECTION_DNN_DATA_WEIGHTS_PARAMS \
  (AI_HANDLE_PTR(&ai_direction_dnn_data_weights_params[1]))
*/

#define AI_DIRECTION_DNN_DATA_CONFIG               (NULL)


#define AI_DIRECTION_DNN_DATA_ACTIVATIONS_SIZES \
  { 264, }
#define AI_DIRECTION_DNN_DATA_ACTIVATIONS_SIZE     (264)
#define AI_DIRECTION_DNN_DATA_ACTIVATIONS_COUNT    (1)
#define AI_DIRECTION_DNN_DATA_ACTIVATION_1_SIZE    (264)



#define AI_DIRECTION_DNN_DATA_WEIGHTS_SIZES \
  { 4528, }
#define AI_DIRECTION_DNN_DATA_WEIGHTS_SIZE         (4528)
#define AI_DIRECTION_DNN_DATA_WEIGHTS_COUNT        (1)
#define AI_DIRECTION_DNN_DATA_WEIGHT_1_SIZE        (4528)



#define AI_DIRECTION_DNN_DATA_ACTIVATIONS_TABLE_GET() \
  (&g_direction_dnn_activations_table[1])

extern ai_handle g_direction_dnn_activations_table[1 + 2];



#define AI_DIRECTION_DNN_DATA_WEIGHTS_TABLE_GET() \
  (&g_direction_dnn_weights_table[1])

extern ai_handle g_direction_dnn_weights_table[1 + 2];


#endif    /* DIRECTION_DNN_DATA_PARAMS_H */
