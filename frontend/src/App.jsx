import { useState, useEffect } from 'react'
import toast, { Toaster } from 'react-hot-toast'

function App() {
  const [url, setUrl] = useState('')
  const [file, setFile] = useState(null)
  const [jobId, setJobId] = useState(null)
  const [status, setStatus] = useState(null)
  const [message, setMessage] = useState('')
  const [resultPath, setResultPath] = useState(null)
  const [loading, setLoading] = useState(false)

  const BACKEND_URL = 'http://localhost:8000'

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setMessage('')
    setResultPath(null)
    setStatus(null)

    const formData = new FormData()
    if (file) {
      formData.append('file', file)
    } else if (url) {
      formData.append('url', url)
    } else {
      toast.error('Please provide a URL or upload a file')
      setMessage('Please provide a URL or upload a file')
      setLoading(false)
      return
    }

    const loadToast = toast.loading('Starting job...')
    try {
      const response = await fetch(`${BACKEND_URL}/job`, {
        method: 'POST',
        body: formData,
      })
      const data = await response.json()
      toast.dismiss(loadToast)
      toast.success('Job started! Processing video...')
      setJobId(data.job_id)
      setStatus(data.status)
      pollStatus(data.job_id)
    } catch (error) {
      toast.dismiss(loadToast)
      toast.error('Error creating job: ' + error.message)
      setMessage('Error creating job: ' + error.message)
      setLoading(false)
    }
  }

  const pollStatus = (id) => {
    const interval = setInterval(async () => {
      try {
        const response = await fetch(`${BACKEND_URL}/job/${id}`)
        const data = await response.json()
        setStatus(data.status)
        setMessage(data.message)

        if (data.status === 'completed' || data.status === 'failed') {
          clearInterval(interval)
          setLoading(false)
          if (data.status === 'completed') {
            setResultPath(`${BACKEND_URL}/job/${id}/result`)
            toast.success('Video processing complete! Ready to download.', {
              duration: 5000,
              icon: '🎉',
            })
          } else {
            toast.error('Job failed: ' + data.message)
          }
        }
      } catch (error) {
        clearInterval(interval)
        toast.error('Error polling status')
        setMessage('Error polling status: ' + error.message)
        setLoading(false)
      }
    }, 2000)
  }

  const handleDownload = () => {
    toast.success('Download started!', {
      icon: '⬇️',
    })
  }

  return (
    <div className="min-h-screen bg-gray-900 text-white flex flex-col items-center justify-center p-4">
      <Toaster position="top-center" reverseOrder={false} />
      <h1 className="text-4xl font-bold mb-8 text-transparent bg-clip-text bg-gradient-to-r from-purple-400 to-pink-600">
        Auto Shorts Generator
      </h1>

      <div className="w-full max-w-md bg-gray-800 p-6 rounded-xl shadow-lg border border-gray-700">
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-2">YouTube URL</label>
            <input
              type="text"
              placeholder="https://youtube.com/..."
              className="w-full p-2 rounded bg-gray-700 border border-gray-600 focus:border-purple-500 focus:outline-none"
              value={url}
              onChange={(e) => { setUrl(e.target.value); setFile(null); }}
              disabled={!!file}
            />
          </div>

          <div className="text-center text-gray-500">- OR -</div>

          <div>
            <label className="block text-sm font-medium mb-2">Upload Video</label>
            <input
              type="file"
              accept="video/*"
              className="w-full p-2 rounded bg-gray-700 border border-gray-600 focus:border-purple-500 focus:outline-none"
              onChange={(e) => { setFile(e.target.files[0]); setUrl(''); }}
              disabled={!!url}
            />
          </div>

          <button
            type="submit"
            disabled={loading}
            className={`w-full py-3 rounded-lg font-bold transition-all ${loading
                ? 'bg-gray-600 cursor-not-allowed'
                : 'bg-gradient-to-r from-purple-500 to-pink-500 hover:from-purple-600 hover:to-pink-600 transform hover:scale-105'
              }`}
          >
            {loading ? 'Processing...' : 'Create Short'}
          </button>
        </form>

        {status && (
          <div className="mt-6 p-4 rounded bg-gray-900 border border-gray-800">
            <h3 className="text-lg font-semibold mb-2">Status: <span className={status === 'completed' ? 'text-green-400' : status === 'failed' ? 'text-red-400' : 'text-yellow-400'}>{status.toUpperCase()}</span></h3>
            <p className="text-sm text-gray-400">{message}</p>
          </div>
        )}

        {resultPath && (
          <div className="mt-6">
            <h3 className="text-lg font-semibold mb-2">Result:</h3>
            <video
              src={resultPath}
              controls
              className="w-full rounded-lg shadow-lg border border-purple-500/50"
            />
            <a
              href={resultPath}
              download="short.mp4"
              onClick={handleDownload}
              className="block mt-4 text-center text-purple-400 hover:text-purple-300 underline"
            >
              Download Video
            </a>
          </div>
        )}
      </div>
    </div>
  )
}

export default App
