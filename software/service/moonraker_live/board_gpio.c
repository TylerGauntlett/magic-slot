// The simulated board's pins and what hangs on them (T-0353). It takes the place of src/linux/gpio.c when run.sh builds
// Klipper's "Linux process" controller, so nothing else of the firmware changes: the real scheduler and stepper code step
// these "motors" in real time, and the switches answer from where the steps have taken them. No gpiochip, no kernel module.
//
// Everything is in one file that the test maps too (BOARD_STATE): `struct board` below, whose twin is `Board` in live.py.
// Pins are those of simulation/klipper/config/mcu-linux.cfg. Steps are counted on the step pin's rising edge.
// What it does not have: friction, lost steps, bounce, vacuum, cards. A switch is a threshold on a step count.
#include <fcntl.h> // open
#include <stdlib.h> // getenv
#include <sys/mman.h> // mmap
#include <unistd.h> // ftruncate
#include "command.h" // shutdown
#include "gpio.h" // gpio_out_write
#include "internal.h" // GPIO
#include "sched.h" // sched_shutdown

DECL_ENUMERATION_RANGE("pin", "gpio0", GPIO(0, 0), MAX_GPIO_LINES);

struct gpio_line { int pin; };
static struct gpio_line lines[MAX_GPIO_LINES];

enum { X_STEP = 2, X_DIR, X_ENABLE, X_STOP, Y_STEP, Y_DIR, Y_ENABLE, Y_STOP, Z_STEP, Z_DIR, Z_ENABLE, Z_STOP,
       PUMP, VALVE, CUP_SWITCH, LIGHTS, COVER, WALL_END };

struct board {
    int32_t pos[3];       // steps from the home switches: X and Y press at 0 and below, Z at 0 and above
    int32_t steps;        // every step made since the file was new
    int32_t floor;        // the cup's switch presses at this Z and below, in steps
    int32_t striker;      // the wall-end switch presses at this X and beyond, in steps
    int32_t cover_open;   // the cover loop
    int32_t boots;        // how often the board has started
    uint8_t out[32];      // each output pin's level
};
static struct board *b;

static struct board *
board(void)
{
    if (b)
        return b;
    int fd = open(getenv("BOARD_STATE"), O_RDWR | O_CLOEXEC);
    if (fd < 0)
        shutdown("BOARD_STATE cannot be opened");
    b = mmap(NULL, sizeof(*b), PROT_READ | PROT_WRITE, MAP_SHARED, fd, 0);
    close(fd);
    if (b == MAP_FAILED)
        shutdown("BOARD_STATE cannot be mapped");
    return b;
}

void
board_init(void)
{
    // A board that starts has its outputs off; where the machine stands does not change.
    int i;
    for (i = 0; i < 32; i++)
        board()->out[i] = 0;
    board()->boots++;
}
DECL_INIT(board_init);

struct gpio_out
gpio_out_setup(uint32_t pin, uint8_t val)
{
    if (pin >= 32)
        shutdown("Not an output pin");
    lines[pin].pin = pin;
    struct gpio_out g = { .line = &lines[pin] };
    gpio_out_reset(g, val);
    return g;
}

void
gpio_out_reset(struct gpio_out g, uint8_t val)
{
    board()->out[g.line->pin] = !!val;
}

void
gpio_out_write(struct gpio_out g, uint8_t val)
{
    int pin = g.line->pin;
    if (val && !b->out[pin] && (pin == X_STEP || pin == Y_STEP || pin == Z_STEP)) {
        b->pos[(pin - X_STEP) / 4] += b->out[pin + 1] ? 1 : -1;
        b->steps++;
    }
    b->out[pin] = !!val;
}

void
gpio_out_toggle_noirq(struct gpio_out g)
{
    gpio_out_write(g, !b->out[g.line->pin]);
}

void
gpio_out_toggle(struct gpio_out g)
{
    gpio_out_toggle_noirq(g);
}

struct gpio_in
gpio_in_setup(uint32_t pin, int8_t pull_up)
{
    if (pin >= 32)
        shutdown("Not an input pin");
    board();
    lines[pin].pin = pin;
    struct gpio_in g = { .line = &lines[pin] };
    return g;
}

void
gpio_in_reset(struct gpio_in g, int8_t pull_up)
{
}

// Every switch is wired normally closed to ground with the pull-up on (`^PIN`): pressed, or its wire broken, reads 1.
uint8_t
gpio_in_read(struct gpio_in g)
{
    switch (g.line->pin) {
    case X_STOP: return b->pos[0] <= 0;
    case Y_STOP: return b->pos[1] <= 0;
    case Z_STOP: return b->pos[2] >= 0;
    case CUP_SWITCH: return b->pos[2] <= b->floor;
    case COVER: return !!b->cover_open;
    case WALL_END: return b->pos[0] >= b->striker;
    }
    return 0;
}
