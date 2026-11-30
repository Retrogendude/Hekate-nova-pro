#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <assert.h>
#define s_printf sprintf
#include <display/tv/dpout.h>
#include <display/tv/usbpd.h>
static unsigned checks;
#define C(x) do {checks++;assert(x);}while(0)

#define PD_ADDR 0x18
#define I2C_1 0
#define FW_TYPE_REG 0x4B
#define MAN_ID_REG 0x4D
#define DEV_ID_REG 0x4E
#define STATUS1_REG 0x03
#define READ_PDOS_SRC_REG 0x08
#define DOCK_ID_MV 5000
#define DOCK_ID_MA 500
#define DOCK_MV 15000
#define DOCK_MA_MIN 2600
#define DOCK_MA_MAX 3000
static bool s_normal_mode,s_read_mode_valid;
static int mode,asleep,fail_status,fail_pdos,bad_id,zero_id,charger,unplug,fault,reads,short_reads,long_reads;
static u32 pdo(u32 mv,u32 ma){return ((mv/50)<<10)|(ma/10);}
static int read_reg(void*b,u32 n,u32 bus,u32 addr,u32 reg,int normal){
 C(bus==I2C_1&&addr==PD_ADDR);reads++;memset(b,0,n);
 if(normal)short_reads++;else long_reads++;
 if(asleep)return 1;
 if(n<=8&&((mode==1&&!normal)||(mode==2&&normal)))return 1;
 u8*out=b;
 if(reg==FW_TYPE_REG)return 0;
 if(reg==MAN_ID_REG){C(n==2);out[0]=zero_id?0:0xB5;out[1]=zero_id?0:4;return 0;}
 if(reg==DEV_ID_REG){C(n==2);out[0]=zero_id?0:bad_id?0x11:0xB0;out[1]=zero_id?0:3;return 0;}
 if(reg==STATUS1_REG){if(fail_status)return 1;u16 st=unplug?0:PD_S1_INSERT;st|=fault?PD_S1_FAULT_MASK:0;memcpy(b,&st,2);return 0;}
 C(reg==READ_PDOS_SRC_REG&&n==29&&!normal);if(fail_pdos)return 1;
 out[0]=8;u32 p0=pdo(5000,charger?3000:500),p1=pdo(15000,2600);memcpy(out+1,&p0,4);memcpy(out+5,&p1,4);return 0;
}
static int i2c_recv_buf_small(void*b,u32 n,u32 bus,u32 addr,u32 reg){return read_reg(b,n,bus,addr,reg,1);}
static int i2c_recv_buf_big(void*b,u32 n,u32 bus,u32 addr,u32 reg){return read_reg(b,n,bus,addr,reg,0);}
static int _rd(u8 reg, void *buf, u32 n)
{
    memset(buf, 0, n);
    if (s_normal_mode && n <= 8)
        return i2c_recv_buf_small(buf, n, I2C_1, PD_ADDR, reg);
    return i2c_recv_buf_big(buf, n, I2C_1, PD_ADDR, reg);
}
static void _pdo_decode(u32 pdo, u32 *mv, u32 *ma)
{
    if (pdo >> 30) { // This handshake supports fixed PDOs only.
        *mv = *ma = 0;
        return;
    }
    *ma = (pdo & 0x3FF) * 10;
    *mv = ((pdo >> 10) & 0x3FF) * 50;
}
static int _identify_read_mode(void)
{
    bool original = s_normal_mode;
    for (u32 attempt = 0; attempt < 2; attempt++) {
        u8 wake[2], man[2], dev[2];
        s_normal_mode = attempt ? !original : original;
        _rd(FW_TYPE_REG, wake, sizeof(wake));
        int r = _rd(MAN_ID_REG, man, sizeof(man));
        r |= _rd(DEV_ID_REG, dev, sizeof(dev));
        if (!r && (man[0] | (u16)man[1] << 8) == 0x04B5 &&
                  (dev[0] | (u16)dev[1] << 8) == 0x03B0) {
            s_read_mode_valid = true;
            return 0;
        }
    }
    s_normal_mode = original;
    s_read_mode_valid = false;
    return 1;
}
int pd_dock_attached(bool *inserted, bool *official_dock)
{
    u8 status[2], pdos[29];
    *inserted = false;
    *official_dock = false;
    if (!s_read_mode_valid && _identify_read_mode())
        return 1;
    int r = _rd(STATUS1_REG, status, sizeof(status));
    if (r) {
        s_read_mode_valid = false;
        return r;
    }
    *inserted = ((status[0] | status[1] << 8) & PD_S1_INSERT) != 0;
    if (!*inserted) {
        u8 id[2];
        r = _rd(DEV_ID_REG, id, sizeof(id));
        if (r) {
            s_read_mode_valid = false;
            return r;
        }
        // All-zero replies from an unresponsive controller are not an unplug.
        if ((id[0] | (u16)id[1] << 8) != 0x03B0) {
            s_read_mode_valid = false;
            return 1;
        }
        return 0;
    }
    if ((status[0] | (u16)status[1] << 8) & PD_S1_FAULT_MASK)
        return 0;
    r = _rd(READ_PDOS_SRC_REG, pdos, sizeof(pdos));
    if (r)
        return r;
    if (pdos[0] != 8)
        return 0;
    u32 mv[2], ma[2];
    for (u32 i = 0; i < 2; i++) {
        const u8 *b = pdos + 1 + i * 4;
        u32 pdo = (u32)b[0] | (u32)b[1] << 8 | (u32)b[2] << 16 | (u32)b[3] << 24;
        _pdo_decode(pdo, &mv[i], &ma[i]);
    }
    *official_dock = mv[0] == DOCK_ID_MV && ma[0] == DOCK_ID_MA &&
                     mv[1] == DOCK_MV && ma[1] >= DOCK_MA_MIN && ma[1] <= DOCK_MA_MAX;
    return 0;
}
static void reset(void){s_normal_mode=s_read_mode_valid=false;mode=asleep=fail_status=fail_pdos=bad_id=zero_id=charger=unplug=fault=reads=short_reads=long_reads=0;}
int main(void){bool inserted,dock;
 reset();C(!pd_dock_attached(&inserted,&dock)&&inserted&&dock&&s_read_mode_valid&&!s_normal_mode);
 reset();mode=1;C(!pd_dock_attached(&inserted,&dock)&&inserted&&dock&&s_read_mode_valid&&s_normal_mode&&short_reads);
 reset();s_normal_mode=true;mode=2;C(!pd_dock_attached(&inserted,&dock)&&dock&&!s_normal_mode);
 reset();asleep=1;C(pd_dock_attached(&inserted,&dock)&&!inserted&&!dock&&!s_read_mode_valid&&reads<=6);
 asleep=0;mode=1;C(!pd_dock_attached(&inserted,&dock)&&inserted&&dock&&s_normal_mode); // wake on a later poll
 reset();zero_id=1;C(pd_dock_attached(&inserted,&dock)&&!inserted&&!dock&&!s_read_mode_valid);
 reset();bad_id=1;C(pd_dock_attached(&inserted,&dock)&&!dock&&!s_read_mode_valid);
 reset();unplug=1;C(!pd_dock_attached(&inserted,&dock)&&!inserted&&!dock);
 reset();charger=1;C(!pd_dock_attached(&inserted,&dock)&&inserted&&!dock);
 reset();fault=1;C(!pd_dock_attached(&inserted,&dock)&&inserted&&!dock);
 reset();fail_status=1;C(pd_dock_attached(&inserted,&dock)&&!s_read_mode_valid&&!dock);
 fail_status=0;mode=1;C(!pd_dock_attached(&inserted,&dock)&&dock&&s_normal_mode); // re-probe read mode after failure
 reset();fail_pdos=1;C(pd_dock_attached(&inserted,&dock)&&inserted&&!dock);
 fail_pdos=0;C(!pd_dock_attached(&inserted,&dock)&&dock);
 reset();C(!pd_dock_attached(&inserted,&dock)&&dock);unplug=1;zero_id=1;
 C(pd_dock_attached(&inserted,&dock)&&!s_read_mode_valid); // all-zero reads are not a confirmed unplug
 printf("PASS: %u passive boot-detection assertions; packet/normal reads, waking controller, fault, charger, unreadable and unplug. No writes or resets.\n",checks);
}
