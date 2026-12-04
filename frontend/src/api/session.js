let tokens = null;
const listeners = new Set();

export function get_tokens() {
  return tokens;
}

export function set_tokens(value) {
  tokens = value;
}

export function clear_session() {
  tokens = null;
  for (const listener of listeners) listener();
}

export function on_expired(listener) {
  listeners.add(listener);
  return () => listeners.delete(listener);
}
