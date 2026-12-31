import { Button } from './Button'
import { Modal } from './Modal'
import { InlineError } from './States'

export function ConfirmDialog({ title, confirmLabel, danger, mutation, onConfirm, onClose, children }) {
  return (
    <Modal title={title} onClose={onClose}>
      <div className="space-y-2 text-[13px] text-muted">{children}</div>
      <div className="mt-2">
        <InlineError error={mutation.error} />
      </div>
      <div className="mt-5 flex justify-end gap-2">
        <Button onClick={onClose}>Cancel</Button>
        <Button
          variant={danger ? 'danger' : 'primary'}
          disabled={mutation.isPending}
          onClick={onConfirm}
        >
          {confirmLabel}
        </Button>
      </div>
    </Modal>
  )
}
