import { useEffect, useRef, useState } from 'react'
import './searchable-select.css'

type SearchableSelectProps = {
  value: string
  options: string[]
  placeholder: string
  ariaLabel: string
  onChange: (value: string) => void
  disabled?: boolean
}

export function SearchableSelect({ value, options, placeholder, ariaLabel, onChange, disabled = false }: SearchableSelectProps) {
  const [text, setText] = useState(value)
  const [open, setOpen] = useState(false)
  const containerRef = useRef<HTMLDivElement>(null)

  useEffect(() => setText(value), [value])
  useEffect(() => {
    const close = (event: PointerEvent) => {
      if (!containerRef.current?.contains(event.target as Node)) setOpen(false)
    }
    document.addEventListener('pointerdown', close)
    return () => document.removeEventListener('pointerdown', close)
  }, [])

  const matches = options.filter(option => option.toLowerCase().includes(text.trim().toLowerCase()))
  const select = (option: string) => {
    setText(option)
    setOpen(false)
    onChange(option)
  }

  return <div className={`searchable-select${open ? ' is-open' : ''}`} ref={containerRef}>
    <input value={text} placeholder={placeholder} aria-label={ariaLabel} aria-autocomplete="list" aria-expanded={open} disabled={disabled} onFocus={() => setOpen(true)} onChange={event => { const next = event.target.value; setText(next); setOpen(true); const exact = options.find(option => option.toLowerCase() === next.trim().toLowerCase()); onChange(exact ?? '') }} />
    {open && !disabled && <div className="searchable-options" role="listbox" aria-label={`${ariaLabel} options`}>
      {matches.length ? matches.map(option => <button type="button" role="option" aria-selected={option === value} key={option} onClick={() => select(option)}>{option}</button>) : <span>No matches</span>}
    </div>}
  </div>
}
