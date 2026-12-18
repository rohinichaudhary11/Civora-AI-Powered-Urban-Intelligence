# Accessibility notes

Civora should remain usable with keyboard navigation, zoom, reduced motion, and screen readers.

- Keep a visible focus state for every interactive control.
- Use real headings and landmarks before adding ARIA attributes.
- Give icon-only buttons an accessible name and expose expanded state for menus.
- Do not communicate status with colour alone; pair severity colours with text.
- Test the public flows at narrow widths and with `prefers-reduced-motion: reduce` enabled.
