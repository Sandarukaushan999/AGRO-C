import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Upload, Leaf, Shield, Zap, BarChart3, Users } from 'lucide-react'

const HomePage = () => {
  const features = [
    {
      icon: Upload,
      title: 'Easy Image Upload',
      description: 'Simply upload a photo of your plant and get instant disease detection results.'
    },
    {
      icon: Leaf,
      title: 'AI-Powered Detection',
      description: 'Advanced machine learning models trained on thousands of plant disease images.'
    },
    {
      icon: Shield,
      title: 'Treatment Recommendations',
      description: 'Get detailed chemical and cultural treatment recommendations with safety warnings.'
    },
    {
      icon: Zap,
      title: 'Real-time Analysis',
      description: 'Fast inference with results in under 500ms for quick decision making.'
    },
    {
      icon: BarChart3,
      title: 'Explainable AI',
      description: 'Grad-CAM heatmaps show exactly which parts of the plant the AI is analyzing.'
    },
    {
      icon: Users,
      title: 'Expert Support',
      description: 'Connect with certified agronomists for professional advice and guidance.'
    }
  ]

  const stats = [
    { label: 'Diseases Detected', value: '10+' },
    { label: 'Accuracy Rate', value: '95%' },
    { label: 'Response Time', value: '<500ms' },
    { label: 'Supported Crops', value: '5+' }
  ]

  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <section className="bg-gradient-to-br from-primary-50 to-secondary-50 py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            <motion.h1
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
              className="text-4xl md:text-6xl font-bold text-gray-900 mb-6"
            >
              AI-Powered Plant
              <span className="text-primary-600"> Disease Detection</span>
            </motion.h1>
            <motion.p
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.2 }}
              className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto"
            >
              Protect your crops with cutting-edge machine learning technology. 
              Upload a photo and get instant disease detection with treatment recommendations.
            </motion.p>
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6, delay: 0.4 }}
              className="flex flex-col sm:flex-row gap-4 justify-center"
            >
              <Link
                to="/upload"
                className="btn-primary text-lg px-8 py-3 flex items-center justify-center space-x-2"
              >
                <Upload className="h-5 w-5" />
                <span>Start Detection</span>
              </Link>
              <Link
                to="/about"
                className="btn-secondary text-lg px-8 py-3"
              >
                Learn More
              </Link>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
            {stats.map((stat, index) => (
              <motion.div
                key={stat.label}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: index * 0.1 }}
                className="text-center"
              >
                <div className="text-3xl md:text-4xl font-bold text-primary-600 mb-2">
                  {stat.value}
                </div>
                <div className="text-gray-600">{stat.label}</div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-gray-900 mb-4">
              Why Choose AGRO-C?
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              Our comprehensive plant disease detection system combines the latest AI technology 
              with practical agricultural knowledge.
            </p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, index) => {
              const Icon = feature.icon
              return (
                <motion.div
                  key={feature.title}
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ duration: 0.6, delay: index * 0.1 }}
                  className="card hover:shadow-lg transition-shadow duration-300"
                >
                  <div className="flex items-center mb-4">
                    <div className="p-2 bg-primary-100 rounded-lg">
                      <Icon className="h-6 w-6 text-primary-600" />
                    </div>
                  </div>
                  <h3 className="text-xl font-semibold text-gray-900 mb-2">
                    {feature.title}
                  </h3>
                  <p className="text-gray-600">
                    {feature.description}
                  </p>
                </motion.div>
              )
            })}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-primary-600 ">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
            Ready to Protect Your Crops?
          </h2>
          <p className="text-xl text-primary-100 mb-8 max-w-2xl mx-auto">
            Join thousands of farmers who trust AGRO-C for accurate plant disease detection 
            and treatment recommendations.
          </p>
          <Link
            to="/upload"
            className="bg-white text-primary-600 hover:bg-gray-100 font-medium py-3 px-8 rounded-lg transition-colors duration-200 inline-flex items-center space-x-2"
          >
            <Upload className="h-5 w-5" />
            <span>Get Started Now</span>
          </Link>
        </div>
      </section>
    </div>
  )
}

export default HomePage 