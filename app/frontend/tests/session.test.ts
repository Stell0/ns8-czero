import { afterEach, beforeEach, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
const transport = vi.hoisted(() => ({ request: vi.fn() }))
vi.mock('axios', () => ({
  default: { create: () => transport, isAxiosError: () => false },
}))
import { useSession } from '../src/stores/session'
import { ApiError, boundary } from '../src/api/client'
const shared = {
  id: '11111111-1111-4111-8111-111111111111',
  name: 'Shared',
  shared: true,
  role: 'reader',
  revision: 1,
}
const protectedSpace = {
  ...shared,
  id: '22222222-2222-4222-8222-222222222222',
  name: 'Private',
  shared: false,
}
beforeEach(() => {
  setActivePinia(createPinia())
  transport.request.mockReset()
  transport.request.mockImplementation(async ({ url }: { url: string }) => ({
    data: url.includes('/me')
      ? {
          id: 'account-a',
          username: 'Alice',
          role: 'reader',
          csrf_token: 'fixture-csrf',
        }
      : { spaces: [shared] },
  }))
})
afterEach(() => vi.restoreAllMocks())

it('rechecks after a denied request without recording browser activity', async () => {
  const session = useSession()
  await session.load(null)
  expect(session.ready).toBe(true)
  transport.request.mockClear()
  boundary.invalidate(new ApiError(403, 'forbidden'))
  await vi.waitFor(() => expect(session.error).toMatchObject({ status: 403 }))
  expect(session.ready).toBe(false)
  expect(transport.request.mock.calls).toHaveLength(2)
  for (const [config] of transport.request.mock.calls)
    expect(config.headers['X-C0-Session-Check']).toBe('1')
})

it('keeps verification and changed-session reload passive', async () => {
  vi.spyOn(document, 'hidden', 'get').mockReturnValue(false)
  let changed = false
  transport.request.mockImplementation(async ({ url, headers }) => {
    if (changed) expect(headers['X-C0-Session-Check']).toBe('1')
    if (url.includes('/me'))
      return {
        data: {
          id: changed ? 'account-b' : 'account-a',
          username: changed ? 'Bob' : 'Alice',
          role: 'reader',
          csrf_token: changed ? 'session-b' : 'session-a',
        },
      }
    if (url.includes(`/spaces/${protectedSpace.id}`)) {
      expect(headers['X-C0-Session-Match']).toBe('session-a')
      if (changed) throw new ApiError(409, 'session_changed')
      return { data: protectedSpace }
    }
    expect(headers['X-C0-Session-Match']).toBe(
      changed ? 'session-b' : 'session-a',
    )
    return { data: { spaces: [protectedSpace] } }
  })
  const session = useSession()
  await session.load(protectedSpace.id)
  expect(session.ready).toBe(true)
  transport.request.mockClear()
  changed = true
  await session.verify()
  expect(session.ready).toBe(true)
  expect(session.profile?.id).toBe('account-b')
  expect(transport.request.mock.calls).toHaveLength(4)
  for (const [config] of transport.request.mock.calls)
    expect(config.headers['X-C0-Session-Check']).toBe('1')
})

it('restarts bootstrap after a changed session before the first page', async () => {
  let profiles = 0
  let pages = 0
  transport.request.mockImplementation(async ({ url, headers }) => {
    if (url.includes('/me')) {
      profiles++
      return {
        data: {
          id: 'account-a',
          username: 'Alice',
          role: 'reader',
          csrf_token: 'session-a',
        },
      }
    }
    expect(headers['X-C0-Session-Match']).toBe('session-a')
    pages++
    if (pages === 1) throw new ApiError(409, 'session_changed')
    return { data: { spaces: [shared] } }
  })
  const session = useSession()
  await session.load(null)
  expect(session.ready).toBe(true)
  expect(session.space?.id).toBe(shared.id)
  expect([profiles, pages]).toEqual([2, 2])
})

it('discards all staged pages after a mid-catalogue A to B to A switch', async () => {
  const first = Array.from({ length: 100 }, (_, index) => ({
    ...shared,
    id: `00000000-0000-4000-8000-${index.toString(16).padStart(12, '0')}`,
    shared: index === 0,
  }))
  first[0] = shared
  const last = { ...protectedSpace, name: 'Last local' }
  let profiles = 0
  const offsets: number[] = []
  transport.request.mockImplementation(async ({ url, headers }) => {
    if (url.includes('/me')) {
      profiles++
      return {
        data: {
          id: 'account-a',
          username: 'Alice',
          role: 'reader',
          csrf_token: 'session-a',
        },
      }
    }
    expect(headers['X-C0-Session-Match']).toBe('session-a')
    const offset = Number(
      new URL(url, 'http://example.test').searchParams.get('offset'),
    )
    offsets.push(offset)
    if (profiles === 1 && offset === 100)
      throw new ApiError(409, 'session_changed')
    return { data: { spaces: offset === 0 ? first : [last] } }
  })
  const session = useSession()
  await session.load(last.id)
  expect(session.ready).toBe(true)
  expect(session.spaces).toHaveLength(101)
  expect(session.space?.name).toBe('Last local')
  expect(offsets).toEqual([0, 100, 0, 100])
})

it('leaves catalogue unready after repeated mismatch or absent profile marker', async () => {
  let pages = 0
  transport.request.mockImplementation(async ({ url }) => {
    if (url.includes('/me'))
      return {
        data: {
          id: 'account-a',
          username: 'Alice',
          role: 'reader',
          csrf_token: 'session-a',
        },
      }
    pages++
    throw new ApiError(409, 'session_changed')
  })
  const session = useSession()
  await session.load(null)
  expect(session.ready).toBe(false)
  expect(session.spaces).toEqual([])
  expect(session.error).toMatchObject({ status: 409, code: 'session_changed' })
  expect(pages).toBe(2)

  transport.request.mockImplementation(async () => ({
    data: {
      id: 'account-a',
      username: 'Alice',
      role: 'reader',
      csrf_token: '',
    },
  }))
  await session.load(null)
  expect(session.ready).toBe(false)
  expect(session.error).toMatchObject({ status: 409, code: 'session_changed' })
})

it('does not publish an older catalogue after a newer load', async () => {
  let release!: (value: { data: { spaces: (typeof shared)[] } }) => void
  let pages = 0
  transport.request.mockImplementation(({ url }) => {
    if (url.includes('/me'))
      return Promise.resolve({
        data: {
          id: 'account-a',
          username: 'Alice',
          role: 'reader',
          csrf_token: 'session-a',
        },
      })
    pages++
    if (pages === 1)
      return new Promise((resolve) => {
        release = resolve
      })
    return Promise.resolve({ data: { spaces: [shared] } })
  })
  const session = useSession()
  const old = session.load(null)
  await vi.waitFor(() => expect(pages).toBe(1))
  await session.load(null)
  release({ data: { spaces: [protectedSpace] } })
  await old
  expect(session.ready).toBe(true)
  expect(session.space?.id).toBe(shared.id)
  expect(session.spaces).toEqual([shared])
})
it('does not silently choose Shared when protected access is denied', async () => {
  const session = useSession()
  await session.load(protectedSpace.id)
  expect(session.ready).toBe(false)
  expect(session.space).toBeUndefined()
  expect(session.error).toMatchObject({ status: 403 })
})
it('rejects ambiguous space selectors before sending any request', async () => {
  transport.request.mockClear()
  const session = useSession()
  await session.load([shared.id, protectedSpace.id])
  await session.load() // Reload must retain the invalid explicit selector.
  expect(session.ready).toBe(false)
  expect(transport.request).not.toHaveBeenCalled()
})
it('allows Reader navigation without loading administrator data', async () => {
  const session = useSession()
  await session.load(null)
  expect(session.ready).toBe(true)
  expect(session.canWrite).toBe(false)
  expect(session.isAdmin).toBe(false)
  expect(
    transport.request.mock.calls.every(
      ([config]) => !config.url.includes('access/accounts'),
    ),
  ).toBe(true)
})
