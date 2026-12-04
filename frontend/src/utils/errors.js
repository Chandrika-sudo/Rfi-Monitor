function messages(value, prefix = '') {
  if (Array.isArray(value)) return value.flatMap((item) => messages(item, prefix));
  if (value && typeof value === 'object') {
    return Object.entries(value).filter(([key]) => !['code', 'missing_ranges', 'layer_code'].includes(key))
      .flatMap(([key, item]) => messages(item, ['message', 'detail', 'non_field_errors'].includes(key) ? prefix : key));
  }
  return value == null ? [] : [`${prefix ? `${prefix.replaceAll('_', ' ')}: ` : ''}${value}`];
}

export function error_info(error) {
  const body = error?.response?.data?.error;
  const details = body?.details;
  const text = details ? messages(details) : [error?.response?.status === 403
    ? 'You do not have permission to perform this action.' : error?.message || 'Unable to connect. Please try again.'];
  return { messages: [...new Set(text)], missing: details?.missing_ranges || [] };
}
