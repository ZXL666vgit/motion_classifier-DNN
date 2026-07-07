#include "i2c_soft.h"
#define SDA_IN()  {GPIOB->MODER &= ~(3<<(9*2)); GPIOB->MODER |= (0<<(9*2));}
#define SDA_OUT() {GPIOB->MODER &= ~(3<<(9*2)); GPIOB->MODER |= (1<<(9*2));}

// SDA -> PB9
// SCL -> PB8




#define SCL_H()  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_8, GPIO_PIN_SET)
#define SCL_L()  HAL_GPIO_WritePin(GPIOB, GPIO_PIN_8, GPIO_PIN_RESET)

#define SDA_READ() HAL_GPIO_ReadPin(GPIOB, GPIO_PIN_9)

static void delay_us(uint32_t us)
{
    for(uint32_t i=0;i<us*10;i++) __NOP();
}

void SDA_H(void)
{
    SDA_OUT();
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_9, GPIO_PIN_SET);
}

void SDA_L(void)
{
    SDA_OUT();
    HAL_GPIO_WritePin(GPIOB, GPIO_PIN_9, GPIO_PIN_RESET);
}

//产生IIC起始信号
void I2C_Start(void)
{
    
    SDA_H();
    SCL_H();
    delay_us(5);

    SDA_L();
    delay_us(5);
    SCL_L();
}

//产生IIC停止信号
void I2C_Stop(void)
{
    
    SCL_L();
    SDA_L();
    delay_us(5);

    SCL_H();
    SDA_H();
    delay_us(5);
}

uint8_t I2C_WaitAck(void)
{
    uint8_t timeout = 0;

     SDA_IN(); 
	
    SDA_H();
    delay_us(1);
    SCL_H();
    delay_us(1);

    while(SDA_READ())
    {
        timeout++;
        if(timeout > 250)
        {
            I2C_Stop();
            return 1;
        }
    }

    SCL_L();
    return 0;
}

//发送1字节
void I2C_SendByte(uint8_t byte) 
{
    

    for(int i=0;i<8;i++)
    {
        SCL_L();

        if(byte & 0x80)
            SDA_H();
        else
            SDA_L();

        byte <<= 1;

        delay_us(2);
        SCL_H();
        delay_us(2);
    }

    SCL_L();
}


//读1字节
uint8_t I2C_ReadByte(uint8_t ack)
{
    uint8_t i, receive = 0;



    for(i=0;i<8;i++)
    {
		
        SCL_L();
        delay_us(2);
		SDA_IN();
        SCL_H();

        receive <<= 1;
        if(SDA_READ()) receive++;

        delay_us(1);
    }

    if (!ack)
        I2C_NAck();
    else
        I2C_Ack();

    return receive;
}

//ACK / NACK
void I2C_Ack(void)
{
    SCL_L();
  
    SDA_L();
    delay_us(2);
    SCL_H();
    delay_us(2);
    SCL_L();
}

void I2C_NAck(void)
{
    SCL_L();
  
    SDA_H();
    delay_us(2);
    SCL_H();
    delay_us(2);
    SCL_L();
}


