import { useEffect, useState } from 'react'

/**
 * Runs an async loader and tracks {data, loading, error}.
 *
 * `loader` receives an AbortSignal so in-flight requests are cancelled when
 * the component unmounts or the dependency list changes. Pass a stable
 * dependency array (primitives), not a new object each render.
 */
export function useApi(loader, deps = []) {
  const [state, setState] = useState({
    data: null,
    loading: true,
    error: null,
  })

  useEffect(() => {
    const controller = new AbortController()
    let active = true

    setState((prev) => ({ ...prev, loading: true, error: null }))

    loader(controller.signal)
      .then((data) => {
        if (active) setState({ data, loading: false, error: null })
      })
      .catch((error) => {
        if (!active || error.name === 'AbortError') return
        setState({ data: null, loading: false, error })
      })

    return () => {
      active = false
      controller.abort()
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps)

  return state
}