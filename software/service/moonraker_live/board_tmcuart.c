// The simulated board's three motor drivers (T-0546). It takes the place of Klipper's src/tmcuart.c, which sends and reads a TMC2209's one-wire
// messages bit by bit: here the message is answered at once from three sets of registers in memory. Klipper's own driver code
// (klippy/extras/tmc2209.py) is what talks to it, so SET_TMC_CURRENT and the step count HOME compares are the machine's.
// A driver here has no motor, no heat and no fault to report. Nothing uses this file unless the configuration has a [tmc2209 ...].
#include <string.h> // memcpy
#include "basecmd.h" // oid_alloc
#include "command.h" // DECL_COMMAND
#include "sched.h" // shutdown

extern uint32_t *board_driver(int address, int which);      // board_gpio.c: 0 IHOLD_IRUN, 1 CHOPCONF, where the test and the step pins see them

enum { ADDRESSES = 4, REGISTERS = 128, GSTAT = 0x01, IFCNT = 0x02, IHOLD_IRUN = 0x10, CHOPCONF = 0x6c };
static uint32_t regs[ADDRESSES][REGISTERS];

struct tmcuart_s { uint8_t pins; };

static uint8_t
crc8(uint8_t *data, int n)
{
    uint8_t crc = 0;
    while (n--) {
        uint8_t b = *data++;
        int i;
        for (i = 0; i < 8; i++, b >>= 1)
            crc = (crc >> 7) ^ (b & 1) ? (crc << 1) ^ 0x07 : crc << 1;
    }
    return crc;
}

// Ten bits a byte on the wire: a start bit (0), eight bits lowest first, a stop bit (1).
static int
wire_bit(uint8_t *wire, int n)
{
    return (wire[n >> 3] >> (n & 7)) & 1;
}

static int
from_wire(uint8_t *wire, int wire_len, uint8_t *msg)
{
    int n = wire_len * 8 / 10, i, k;
    for (i = 0; i < n; i++) {
        msg[i] = 0;
        for (k = 0; k < 8; k++)
            msg[i] |= wire_bit(wire, i * 10 + 1 + k) << k;
    }
    return n;
}

static void
to_wire(uint8_t *msg, int n, uint8_t *wire, int wire_len)
{
    int i, k;
    memset(wire, 0, wire_len);
    for (i = 0; i < n; i++) {
        for (k = 0; k < 8; k++)
            wire[(i * 10 + 1 + k) >> 3] |= ((msg[i] >> k) & 1) << ((i * 10 + 1 + k) & 7);
        wire[(i * 10 + 9) >> 3] |= 1 << ((i * 10 + 9) & 7);
    }
}

void
command_config_tmcuart(uint32_t *args)
{
    oid_alloc(args[0], command_config_tmcuart, sizeof(struct tmcuart_s));
}
DECL_COMMAND(command_config_tmcuart, "config_tmcuart oid=%c rx_pin=%u pull_up=%c tx_pin=%u bit_time=%u");

void
command_tmcuart_send(uint32_t *args)
{
    oid_lookup(args[0], command_config_tmcuart);
    uint8_t *wire = command_decode_ptr(args[2]), msg[8], reply[10];
    if (args[1] > sizeof(reply) || args[3] > sizeof(reply))
        shutdown("tmcuart data too large");
    int n = from_wire(wire, args[1], msg), answers = 0;
    if ((n == 4 || n == 8) && msg[0] == 0xf5 && msg[1] < ADDRESSES && crc8(msg, n - 1) == msg[n - 1]) {
        uint8_t address = msg[1], reg = msg[2] & 0x7f;
        uint32_t *r = regs[address];
        if (n == 8 && msg[2] & 0x80) {
            uint32_t v = (uint32_t)msg[3] << 24 | msg[4] << 16 | msg[5] << 8 | msg[6];
            r[reg] = reg == GSTAT ? r[reg] & ~v : v;                            // GSTAT: a written 1 clears
            r[IFCNT] = (r[IFCNT] + 1) & 0xff;
            if (reg == IHOLD_IRUN || reg == CHOPCONF)
                *board_driver(address, reg == CHOPCONF) = v;
        } else if (n == 4 && args[3] == sizeof(reply)) {
            uint8_t got[8] = { 0x05, 0xff, reg, r[reg] >> 24, r[reg] >> 16, r[reg] >> 8, r[reg] };
            got[7] = crc8(got, 7);
            to_wire(got, 8, reply, sizeof(reply));
            answers = sizeof(reply);
        }
    }
    sendf("tmcuart_response oid=%c read=%*s", args[0], answers, reply);         // no driver at that address: silence, as on the wire
}
DECL_COMMAND(command_tmcuart_send, "tmcuart_send oid=%c write=%*s read=%c");
