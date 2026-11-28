export function csrfHeaders(headers: Record<string, string> = {}) {
  const token = document.cookie.split('; ').find(value => value.startsWith('nagar_csrf_token='))?.split('=').slice(1).join('=')
  return token ? { ...headers, 'X-CSRF-Token': decodeURIComponent(token) } : headers
}

export function apiOptions(options: RequestInit = {}): RequestInit {
  return { ...options, credentials: 'include', headers: csrfHeaders(options.headers as Record<string, string> | undefined) }
}
