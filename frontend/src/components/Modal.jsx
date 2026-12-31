import { useEffect, useRef } from 'react'

/** Uses the browser's own dialog, which handles focus and the Escape key. */
export function Modal({ title, onClose, children }) {
  const ref = useRef(null)

  useEffect(() => {
    const dialog = ref.current
    dialog.showModal()
    return () => dialog.close()
  }, [])

  return (
    <dialog
      ref={ref}
      aria-labelledby="modal-title"
      onCancel={(event) => {
        event.preventDefault()
        onClose()
      }}
      className="m-auto w-[calc(100%-2rem)] max-w-md rounded-lg border border-line bg-surface p-5 text-ink shadow-xl backdrop:bg-ink/30"
    >
      <h2 id="modal-title" className="mb-4 text-base font-semibold">
        {title}
      </h2>
      {children}
    </dialog>
  )
}
