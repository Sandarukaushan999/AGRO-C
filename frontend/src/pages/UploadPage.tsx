import { useState } from 'react'
import { motion } from 'framer-motion'
import { Upload, Camera, FileImage, AlertTriangle, CheckCircle, XCircle } from 'lucide-react'
import { useDropzone } from 'react-dropzone'
import toast from 'react-hot-toast'

const UploadPage = () => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [preview, setPreview] = useState<string | null>(null)
  const [isUploading, setIsUploading] = useState(false)
  const [prediction, setPrediction] = useState<any>(null)
  const [cropType, setCropType] = useState('tomato')
  const [plantAge, setPlantAge] = useState('')

  const onDrop = (acceptedFiles: File[]) => {
    const file = acceptedFiles[0]
    if (file) {
      setSelectedFile(file)
      const reader = new FileReader()
      reader.onload = () => {
        setPreview(reader.result as string)
      }
      reader.readAsDataURL(file)
    }
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'image/*': ['.jpeg', '.jpg', '.png', '.webp']
    },
    multiple: false,
    maxSize: 10 * 1024 * 1024 // 10MB
  })

  const handleSubmit = async () => {
    if (!selectedFile) {
      toast.error('Please select an image first')
      return
    }

    setIsUploading(true)
    setPrediction(null)

    try {
      const formData = new FormData()
      formData.append('file', selectedFile)
      formData.append('crop_type', cropType)
      if (plantAge) {
        formData.append('plant_age', plantAge)
      }

      const response = await fetch('/api/v1/predictions/', {
        method: 'POST',
        body: formData
      })

      if (!response.ok) {
        throw new Error('Prediction failed')
      }

      const result = await response.json()
      setPrediction(result)
      toast.success('Analysis completed successfully!')
    } catch (error) {
      console.error('Upload error:', error)
      toast.error('Failed to analyze image. Please try again.')
    } finally {
      setIsUploading(false)
    }
  }

  const resetForm = () => {
    setSelectedFile(null)
    setPreview(null)
    setPrediction(null)
    setCropType('tomato')
    setPlantAge('')
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-4">
            Plant Disease Detection
          </h1>
          <p className="text-lg text-gray-600">
            Upload a photo of your plant to detect diseases and get treatment recommendations
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Upload Section */}
          <div className="space-y-6">
            <div className="card">
              <h2 className="text-xl font-semibold mb-4">Upload Image</h2>
              
              {/* Dropzone */}
              <div
                {...getRootProps()}
                className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
                  isDragActive
                    ? 'border-primary-400 bg-primary-50'
                    : 'border-gray-300 hover:border-primary-400 hover:bg-gray-50'
                }`}
              >
                <input {...getInputProps()} />
                {preview ? (
                  <div className="space-y-4">
                    <img
                      src={preview}
                      alt="Preview"
                      className="max-w-full h-64 object-cover rounded-lg mx-auto"
                    />
                    <p className="text-sm text-gray-600">
                      Click to change image or drag and drop
                    </p>
                  </div>
                ) : (
                  <div className="space-y-4">
                    <div className="mx-auto w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center">
                      {isDragActive ? (
                        <Upload className="h-8 w-8 text-primary-600" />
                      ) : (
                        <FileImage className="h-8 w-8 text-gray-400" />
                      )}
                    </div>
                    <div>
                      <p className="text-lg font-medium text-gray-900">
                        {isDragActive ? 'Drop the image here' : 'Upload plant image'}
                      </p>
                      <p className="text-sm text-gray-600 mt-1">
                        Drag and drop or click to select
                      </p>
                    </div>
                  </div>
                )}
              </div>

              {/* Form Fields */}
              <div className="mt-6 space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Crop Type
                  </label>
                  <select
                    value={cropType}
                    onChange={(e) => setCropType(e.target.value)}
                    className="input-field"
                  >
                    <option value="tomato">Tomato</option>
                    <option value="strawberry">Strawberry</option>
                    <option value="potato">Potato</option>
                    <option value="corn">Corn</option>
                    <option value="wheat">Wheat</option>
                  </select>
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Plant Age (Optional)
                  </label>
                  <input
                    type="text"
                    value={plantAge}
                    onChange={(e) => setPlantAge(e.target.value)}
                    placeholder="e.g., seedling, mature, flowering"
                    className="input-field"
                  />
                </div>

                <div className="flex space-x-4">
                  <button
                    onClick={handleSubmit}
                    disabled={!selectedFile || isUploading}
                    className="btn-primary flex-1 flex items-center justify-center space-x-2 disabled:opacity-50 disabled:cursor-not-allowed"
                  >
                    {isUploading ? (
                      <>
                        <div className="loading-spinner"></div>
                        <span>Analyzing...</span>
                      </>
                    ) : (
                      <>
                        <Camera className="h-5 w-5" />
                        <span>Analyze Image</span>
                      </>
                    )}
                  </button>
                  
                  {selectedFile && (
                    <button
                      onClick={resetForm}
                      className="btn-secondary"
                    >
                      Reset
                    </button>
                  )}
                </div>
              </div>
            </div>
          </div>

          {/* Results Section */}
          <div className="space-y-6">
            {prediction && (
              <motion.div
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                className="card"
              >
                <h2 className="text-xl font-semibold mb-4">Analysis Results</h2>
                
                {/* Health Status */}
                <div className="mb-6">
                  <div className="flex items-center space-x-3 mb-2">
                    {prediction.healthy_or_diseased.label === 'healthy' ? (
                      <CheckCircle className="h-6 w-6 text-green-500" />
                    ) : (
                      <XCircle className="h-6 w-6 text-red-500" />
                    )}
                    <span className="text-lg font-medium">
                      {prediction.healthy_or_diseased.label === 'healthy' ? 'Healthy' : 'Diseased'}
                    </span>
                  </div>
                  <div className="bg-gray-100 rounded-lg p-3">
                    <div className="flex justify-between items-center mb-1">
                      <span className="text-sm text-gray-600">Confidence</span>
                      <span className="text-sm font-medium">
                        {(prediction.healthy_or_diseased.confidence * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-primary-600 h-2 rounded-full transition-all duration-300"
                        style={{ width: `${prediction.healthy_or_diseased.confidence * 100}%` }}
                      ></div>
                    </div>
                  </div>
                </div>

                {/* Disease Predictions */}
                {prediction.disease_predictions && prediction.disease_predictions.length > 0 && (
                  <div className="mb-6">
                    <h3 className="text-lg font-medium mb-3">Detected Diseases</h3>
                    <div className="space-y-3">
                      {prediction.disease_predictions.map((disease: any, index: number) => (
                        <div key={index} className="bg-red-50 border border-red-200 rounded-lg p-3">
                          <div className="flex justify-between items-center mb-1">
                            <span className="font-medium text-red-800">{disease.name}</span>
                            <span className="text-sm text-red-600">
                              {(disease.confidence * 100).toFixed(1)}%
                            </span>
                          </div>
                          <div className="w-full bg-red-200 rounded-full h-2">
                            <div
                              className="bg-red-500 h-2 rounded-full transition-all duration-300"
                              style={{ width: `${disease.confidence * 100}%` }}
                            ></div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Treatment Recommendations */}
                {prediction.treatment_recommendations && prediction.treatment_recommendations.length > 0 && (
                  <div className="mb-6">
                    <h3 className="text-lg font-medium mb-3">Treatment Recommendations</h3>
                    <div className="space-y-3">
                      {prediction.treatment_recommendations.slice(0, 3).map((treatment: any, index: number) => (
                        <div key={index} className="bg-blue-50 border border-blue-200 rounded-lg p-3">
                          <div className="flex items-start space-x-3">
                            <div className="flex-shrink-0">
                              <div className="w-2 h-2 bg-blue-500 rounded-full mt-2"></div>
                            </div>
                            <div className="flex-1">
                              <h4 className="font-medium text-blue-900">{treatment.name}</h4>
                              <p className="text-sm text-blue-700 mt-1">{treatment.type}</p>
                              {treatment.dosage && (
                                <p className="text-sm text-blue-600 mt-1">
                                  <strong>Dosage:</strong> {treatment.dosage}
                                </p>
                              )}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Disclaimer */}
                <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                  <div className="flex items-start space-x-3">
                    <AlertTriangle className="h-5 w-5 text-yellow-600 mt-0.5" />
                    <div className="text-sm text-yellow-800">
                      <strong>Important:</strong> Treatment recommendations are informational only. 
                      Always consult certified agronomists and follow local regulations before applying any chemicals.
                    </div>
                  </div>
                </div>
              </motion.div>
            )}

            {/* Instructions */}
            {!prediction && (
              <div className="card">
                <h2 className="text-xl font-semibold mb-4">How to Use</h2>
                <div className="space-y-4">
                  <div className="flex items-start space-x-3">
                    <div className="flex-shrink-0 w-6 h-6 bg-primary-100 rounded-full flex items-center justify-center">
                      <span className="text-sm font-medium text-primary-600">1</span>
                    </div>
                    <p className="text-gray-600">
                      Upload a clear photo of the plant leaves or affected area
                    </p>
                  </div>
                  <div className="flex items-start space-x-3">
                    <div className="flex-shrink-0 w-6 h-6 bg-primary-100 rounded-full flex items-center justify-center">
                      <span className="text-sm font-medium text-primary-600">2</span>
                    </div>
                    <p className="text-gray-600">
                      Select the crop type and optionally add plant age information
                    </p>
                  </div>
                  <div className="flex items-start space-x-3">
                    <div className="flex-shrink-0 w-6 h-6 bg-primary-100 rounded-full flex items-center justify-center">
                      <span className="text-sm font-medium text-primary-600">3</span>
                    </div>
                    <p className="text-gray-600">
                      Click "Analyze Image" to get instant disease detection and treatment recommendations
                    </p>
                  </div>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}

export default UploadPage 