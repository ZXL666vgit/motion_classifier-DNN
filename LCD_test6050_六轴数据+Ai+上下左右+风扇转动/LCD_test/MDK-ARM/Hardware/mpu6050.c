#include "mpu6050.h"

//写寄存器函数
void MPU6050_WriteReg(uint8_t reg, uint8_t data)
{
    I2C_Start();
    I2C_SendByte(0xD0);   // MPU6050写地址（0x68<<1 | 0）
    I2C_WaitAck();

    I2C_SendByte(reg);
    I2C_WaitAck();

    I2C_SendByte(data);
    I2C_WaitAck();

    I2C_Stop();
}

//读寄存器函数
uint8_t MPU6050_ReadReg(uint8_t reg)
{
    uint8_t data;

    I2C_Start();
    I2C_SendByte(0xD0);   // 写地址
    I2C_WaitAck();

    I2C_SendByte(reg);
    I2C_WaitAck();

    I2C_Start();
    I2C_SendByte(0xD1);   // 读地址
    I2C_WaitAck();

    data = I2C_ReadByte(0); // NACK
    I2C_Stop();

    return data;
}

//mpu6050初始化
void MPU6050_Init(void)
{
    MPU6050_WriteReg(0x6B, 0x80); // 复位
    HAL_Delay(100);

    MPU6050_WriteReg(0x6B, 0x00); // 唤醒，解除睡眠

    MPU6050_WriteReg(0x1A, 0x03); // DLPF滤波
    MPU6050_WriteReg(0x19, 0x19); // 采样率 1K/8 = 125Hz

    MPU6050_WriteReg(0x1B, 0x18); // ±2000dps
    MPU6050_WriteReg(0x1C, 0x00); // ±2g
}

//串口发数据到电脑串口助手，读id = 0x68
uint8_t MPU6050_ReadID(void)
{
    return MPU6050_ReadReg(0x75);
}

//连续读取函数
void MPU6050_ReadBytes(uint8_t reg, uint8_t *buf, uint8_t len)
{
    I2C_Start();
    I2C_SendByte(0xD0);
    I2C_WaitAck();

    I2C_SendByte(reg);
    I2C_WaitAck();

    I2C_Start();
    I2C_SendByte(0xD1);
    I2C_WaitAck();

    while(len)
    {
        if(len == 1)
            *buf = I2C_ReadByte(0); // NACK
        else
            *buf = I2C_ReadByte(1); // ACK

        buf++;
        len--;
    }

    I2C_Stop();
}

//六轴读取函数
void MPU6050_GetData(int16_t *ax, int16_t *ay, int16_t *az,
                     int16_t *gx, int16_t *gy, int16_t *gz)
{
    uint8_t buf[14];

    MPU6050_ReadBytes(MPU_ACCEL_XOUT_H, buf, 14);

    *ax = (int16_t)(buf[0] << 8 | buf[1]);
    *ay = (int16_t)(buf[2] << 8 | buf[3]);
    *az = (int16_t)(buf[4] << 8 | buf[5]);

    *gx = (int16_t)(buf[8] << 8 | buf[9]);
    *gy = (int16_t)(buf[10] << 8 | buf[11]);
    *gz = (int16_t)(buf[12] << 8 | buf[13]);
}
