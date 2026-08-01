//! Platform-free line protocol.
//!
//! Default: `std` (host tests + PIO native staticlib).
//! Device: `--no-default-features` for `no_std` + your panic handler / cross target.
#![cfg_attr(not(feature = "std"), no_std)]

use core::ffi::c_char;

const LINE_CAPACITY: usize = 64;

#[cfg(not(feature = "std"))]
#[panic_handler]
fn panic_handler(_info: &core::panic::PanicInfo) -> ! {
    loop {}
}

/// Newline-framed buffer (C-compatible layout).
#[repr(C)]
pub struct LineProtocol {
    line_buffer: [c_char; LINE_CAPACITY],
    line_length: usize,
}

impl LineProtocol {
    fn clear_line(&mut self) {
        self.line_length = 0;
        self.line_buffer[0] = 0;
    }

    fn push_byte_inner(&mut self, byte: u8, out_response: &mut [u8]) -> bool {
        if byte == b'\n' {
            if self.line_length > 0
                && self.line_buffer[self.line_length - 1] as u8 == b'\r'
            {
                self.line_length -= 1;
                self.line_buffer[self.line_length] = 0;
            } else {
                self.line_buffer[self.line_length] = 0;
            }

            let is_ping = self.line_equals(b"PING");
            self.clear_line();
            if !is_ping {
                return false;
            }
            let response = b"PONG\n\0";
            if out_response.len() < response.len() {
                return false;
            }
            out_response[..response.len()].copy_from_slice(response);
            return true;
        }

        if self.line_length + 1 >= LINE_CAPACITY {
            self.clear_line();
            return false;
        }
        self.line_buffer[self.line_length] = byte as c_char;
        self.line_length += 1;
        false
    }

    fn line_equals(&self, expected: &[u8]) -> bool {
        if self.line_length != expected.len() {
            return false;
        }
        for (index, expected_byte) in expected.iter().enumerate() {
            if self.line_buffer[index] as u8 != *expected_byte {
                return false;
            }
        }
        true
    }
}

/// # Safety
/// `protocol` must be a valid exclusive pointer.
#[no_mangle]
pub unsafe extern "C" fn line_protocol_init(protocol: *mut LineProtocol) {
    if protocol.is_null() {
        return;
    }
    (*protocol).clear_line();
}

/// # Safety
/// `protocol` and `out_response` must be valid; `out_response` has `out_response_capacity` bytes.
#[no_mangle]
pub unsafe extern "C" fn line_protocol_push_byte(
    protocol: *mut LineProtocol,
    byte: u8,
    out_response: *mut c_char,
    out_response_capacity: usize,
) -> i32 {
    if protocol.is_null() || out_response.is_null() || out_response_capacity < 6 {
        return 0;
    }
    let out_slice =
        core::slice::from_raw_parts_mut(out_response as *mut u8, out_response_capacity);
    if (*protocol).push_byte_inner(byte, out_slice) {
        1
    } else {
        0
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn feed(protocol: &mut LineProtocol, text: &str) -> Option<String> {
        let mut out = [0u8; 32];
        for byte in text.bytes() {
            if protocol.push_byte_inner(byte, &mut out) {
                let end = out.iter().position(|&b| b == 0).unwrap_or(out.len());
                return Some(String::from_utf8_lossy(&out[..end]).into_owned());
            }
        }
        None
    }

    #[test]
    fn ping_produces_pong() {
        let mut protocol = LineProtocol {
            line_buffer: [0; LINE_CAPACITY],
            line_length: 0,
        };
        assert_eq!(feed(&mut protocol, "PING\n").as_deref(), Some("PONG\n"));
    }

    #[test]
    fn ping_crlf_produces_pong() {
        let mut protocol = LineProtocol {
            line_buffer: [0; LINE_CAPACITY],
            line_length: 0,
        };
        assert_eq!(feed(&mut protocol, "PING\r\n").as_deref(), Some("PONG\n"));
    }

    #[test]
    fn unknown_line_ignored() {
        let mut protocol = LineProtocol {
            line_buffer: [0; LINE_CAPACITY],
            line_length: 0,
        };
        assert!(feed(&mut protocol, "NOPE\n").is_none());
    }
}
