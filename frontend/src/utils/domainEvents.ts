type DomainEventName = 'patient-changed' | 'record-changed'

type DomainEventDetail = {
  source?: string
  at: number
}

type DomainEventHandler = (detail: DomainEventDetail) => void

function emitDomainEvent(name: DomainEventName, source?: string) {
  window.dispatchEvent(
    new CustomEvent<DomainEventDetail>(name, {
      detail: {
        source,
        at: Date.now(),
      },
    }),
  )
}

function listenDomainEvent(name: DomainEventName, handler: DomainEventHandler) {
  const listener = (event: Event) => {
    const detail = (event as CustomEvent<DomainEventDetail>).detail ?? { at: Date.now() }
    handler(detail)
  }

  window.addEventListener(name, listener)
  return () => window.removeEventListener(name, listener)
}

export function emitPatientChanged(source?: string) {
  emitDomainEvent('patient-changed', source)
}

export function onPatientChanged(handler: DomainEventHandler) {
  return listenDomainEvent('patient-changed', handler)
}

export function emitRecordChanged(source?: string) {
  emitDomainEvent('record-changed', source)
}

export function onRecordChanged(handler: DomainEventHandler) {
  return listenDomainEvent('record-changed', handler)
}
