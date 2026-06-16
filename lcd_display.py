"""
LCD display wrapper.

The real display path uses a common RPLCD I2C interface. If the library or
hardware is unavailable, output is printed to the console.
"""

import config


class LCDDisplay:
    """Shows two-line status messages on I2C LCD or console."""

    def __init__(self, mock_mode: bool = config.MOCK_MODE):
        self.mock_mode = mock_mode
        self.lcd = None

        if not self.mock_mode:
            self._setup_real_lcd()

    def _setup_real_lcd(self) -> None:
        try:
            from RPLCD.i2c import CharLCD

            self.lcd = CharLCD(
                i2c_expander="PCF8574",
                address=config.LCD_I2C_ADDRESS,
                port=1,
                cols=config.LCD_COLUMNS,
                rows=config.LCD_ROWS,
            )
        except Exception as exc:
            print(f"[WARN] LCD setup failed. Using console display. Error: {exc}")
            self.mock_mode = True
            self.lcd = None

    def show_message(self, line1: str, line2: str = "") -> None:
        """Display a two-line message."""
        if self.mock_mode or self.lcd is None:
            print(f"[LCD] {line1}")
            if line2:
                print(f"[LCD] {line2}")
            return

        try:
            self.lcd.clear()
            self.lcd.write_string(_fit_lcd_line(line1))
            if line2:
                self.lcd.cursor_pos = (1, 0)
                self.lcd.write_string(_fit_lcd_line(line2))
        except Exception as exc:
            print(f"[WARN] LCD write failed: {exc}")
            print(f"[LCD] {line1}")
            if line2:
                print(f"[LCD] {line2}")

    def cleanup(self) -> None:
        if self.lcd is not None:
            try:
                clear_on_exit = getattr(config, "LCD_CLEAR_ON_EXIT", True)
                if clear_on_exit:
                    self.lcd.clear()
                self.lcd.close(clear=clear_on_exit)
            except Exception:
                pass


def _fit_lcd_line(text: str) -> str:
    """Trim long LCD text to avoid wrapping on a 16x2 display."""
    return str(text)[: config.LCD_COLUMNS]
