import { useCallback, useEffect, useState } from 'react'
import { client } from '../api/client'
import { readError } from '../api/errors'

// Loads data for a page: const { data, error, isLoading, reload } = useApi('/endpoints/')
// It loads again every refreshSeconds, and when the value of refreshKey changes.
export function useApi(url, { refreshSeconds, refreshKey } = {}) {
  const [result, setResult] = useState({ url: null, data: null, error: '' })
  const [reloadCount, setReloadCount] = useState(0)
  const reload = useCallback(() => setReloadCount((count) => count + 1), [])

  useEffect(() => {
    // If the url changes before the answer comes, the old answer is ignored.
    let isCurrent = true
    client
      .get(url)
      .then((response) => {
        if (isCurrent) setResult({ url, data: response.data, error: '' })
      })
      .catch((error) => {
        if (!isCurrent) return
        // If only a refresh failed, keep showing the data we already have.
        setResult((old) => ({
          url,
          data: old.url === url ? old.data : null,
          error: readError(error).message,
        }))
      })
    return () => {
      isCurrent = false
    }
  }, [url, reloadCount, refreshKey])

  useEffect(() => {
    if (!refreshSeconds) return
    const timer = setInterval(() => {
      if (!document.hidden) reload()
    }, refreshSeconds * 1000)
    return () => clearInterval(timer)
  }, [refreshSeconds, reload])

  const isLoading = result.url !== url
  return {
    data: isLoading ? null : result.data,
    error: isLoading ? '' : result.error,
    isLoading,
    reload,
  }
}
