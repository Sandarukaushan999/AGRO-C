import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { History, Calendar, Image, Eye, Trash2 } from 'lucide-react'
import { format } from 'date-fns'

const HistoryPage = () => {
  const [predictions, setPredictions] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchHistory()
  }, [])

  const fetchHistory = async () => {
    try {
      const response = await fetch('/api/v1/predictions/history')
      if (response.ok) {
        const data = await response.json()
        setPredictions(data)
      }
    } catch (error) {
      console.error('Error fetching history:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 py-8">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <div className="loading-spinner mx-auto"></div>
            <p className="mt-4 text-gray-600">Loading prediction history...</p>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-4">
            Prediction History
          </h1>
          <p className="text-lg text-gray-600">
            View your previous plant disease detection results
          </p>
        </div>

        {predictions.length === 0 ? (
          <div className="text-center py-12">
            <History className="h-16 w-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-2">No predictions yet</h3>
            <p className="text-gray-600 mb-6">
              Start by uploading an image to detect plant diseases
            </p>
            <a
              href="/upload"
              className="btn-primary inline-flex items-center space-x-2"
            >
              <Image className="h-5 w-5" />
              <span>Upload Image</span>
            </a>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {predictions.map((prediction, index) => (
              <motion.div
                key={prediction.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.3, delay: index * 0.1 }}
                className="card hover:shadow-lg transition-shadow duration-300"
              >
                {/* Image Preview */}
                <div className="relative mb-4">
                  <img
                    src={prediction.image_url}
                    alt="Plant"
                    className="w-full h-48 object-cover rounded-lg"
                  />
                  <div className="absolute top-2 right-2">
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      prediction.healthy_or_diseased.label === 'healthy'
                        ? 'bg-green-100 text-green-800'
                        : 'bg-red-100 text-red-800'
                    }`}>
                      {prediction.healthy_or_diseased.label === 'healthy' ? 'Healthy' : 'Diseased'}
                    </span>
                  </div>
                </div>

                {/* Prediction Details */}
                <div className="space-y-3">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center space-x-2">
                      <Calendar className="h-4 w-4 text-gray-400" />
                      <span className="text-sm text-gray-600">
                        {format(new Date(prediction.created_at), 'MMM dd, yyyy')}
                      </span>
                    </div>
                    <span className="text-sm text-gray-500">
                      {format(new Date(prediction.created_at), 'HH:mm')}
                    </span>
                  </div>

                  {prediction.crop_type && (
                    <div>
                      <span className="text-sm font-medium text-gray-700">Crop:</span>
                      <span className="text-sm text-gray-600 ml-2 capitalize">
                        {prediction.crop_type}
                      </span>
                    </div>
                  )}

                  {/* Confidence */}
                  <div>
                    <div className="flex justify-between items-center mb-1">
                      <span className="text-sm text-gray-600">Confidence</span>
                      <span className="text-sm font-medium">
                        {(prediction.healthy_or_diseased.confidence * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className={`h-2 rounded-full transition-all duration-300 ${
                          prediction.healthy_or_diseased.label === 'healthy'
                            ? 'bg-green-500'
                            : 'bg-red-500'
                        }`}
                        style={{ width: `${prediction.healthy_or_diseased.confidence * 100}%` }}
                      ></div>
                    </div>
                  </div>

                  {/* Disease Predictions */}
                  {prediction.disease_predictions && prediction.disease_predictions.length > 0 && (
                    <div>
                      <h4 className="text-sm font-medium text-gray-700 mb-2">Detected Diseases:</h4>
                      <div className="space-y-1">
                        {prediction.disease_predictions.slice(0, 2).map((disease: any, idx: number) => (
                          <div key={idx} className="flex justify-between items-center">
                            <span className="text-sm text-gray-600">{disease.name}</span>
                            <span className="text-sm text-gray-500">
                              {(disease.confidence * 100).toFixed(1)}%
                            </span>
                          </div>
                        ))}
                        {prediction.disease_predictions.length > 2 && (
                          <span className="text-xs text-gray-500">
                            +{prediction.disease_predictions.length - 2} more
                          </span>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Actions */}
                  <div className="flex space-x-2 pt-2">
                    <button className="flex-1 btn-secondary text-sm py-1">
                      <Eye className="h-4 w-4 mr-1" />
                      View Details
                    </button>
                    <button className="btn-secondary text-sm py-1 px-2">
                      <Trash2 className="h-4 w-4" />
                    </button>
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default HistoryPage 