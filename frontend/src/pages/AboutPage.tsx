import { motion } from 'framer-motion'
import { Leaf, Brain, Shield, Users, Zap, BarChart3 } from 'lucide-react'

const AboutPage = () => {
  const features = [
    {
      icon: Brain,
      title: 'Advanced AI Technology',
      description: 'Powered by state-of-the-art deep learning models trained on thousands of plant disease images.'
    },
    {
      icon: Zap,
      title: 'Real-time Analysis',
      description: 'Get instant results in under 500ms with our optimized inference pipeline.'
    },
    {
      icon: Shield,
      title: 'Expert Recommendations',
      description: 'Receive detailed treatment recommendations from our curated database of agricultural solutions.'
    },
    {
      icon: BarChart3,
      title: 'Explainable AI',
      description: 'Understand how our AI makes decisions with Grad-CAM heatmaps and confidence scores.'
    },
    {
      icon: Users,
      title: 'Community Driven',
      description: 'Contribute to improving our models by providing feedback on predictions.'
    },
    {
      icon: Leaf,
      title: 'Multi-Crop Support',
      description: 'Detect diseases across multiple crop types including tomatoes, strawberries, and more.'
    }
  ]

  const stats = [
    { label: 'Accuracy Rate', value: '95%+', description: 'On test datasets' },
    { label: 'Response Time', value: '<500ms', description: 'Average inference time' },
    { label: 'Diseases Detected', value: '10+', description: 'Common plant diseases' },
    { label: 'Supported Crops', value: '5+', description: 'And growing' }
  ]

  const team = [
    {
      name: 'AI Research Team',
      role: 'Machine Learning & Computer Vision',
      description: 'Developing and optimizing disease detection models'
    },
    {
      name: 'Agricultural Experts',
      role: 'Domain Knowledge & Validation',
      description: 'Ensuring accurate disease identification and treatment recommendations'
    },
    {
      name: 'Software Engineers',
      role: 'Full-Stack Development',
      description: 'Building robust, scalable, and user-friendly applications'
    }
  ]

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Hero Section */}
      <section className="bg-gradient-to-br from-primary-50 to-secondary-50 py-20">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <motion.h1
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            className="text-4xl md:text-6xl font-bold text-gray-900 mb-6"
          >
            About <span className="text-primary-600">AGRO-C</span>
          </motion.h1>
          <motion.p
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2 }}
            className="text-xl text-gray-600 max-w-3xl mx-auto"
          >
            AGRO-C is an AI-powered plant disease detection system designed to help farmers 
            protect their crops with cutting-edge machine learning technology and expert knowledge.
          </motion.p>
        </div>
      </section>

      {/* Mission Section */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.6 }}
            >
              <h2 className="text-3xl font-bold text-gray-900 mb-6">Our Mission</h2>
              <p className="text-lg text-gray-600 mb-6">
                We believe that every farmer deserves access to advanced technology that can help 
                protect their crops and improve yields. Our mission is to democratize AI-powered 
                agricultural diagnostics and make plant disease detection accessible to farmers worldwide.
              </p>
              <p className="text-lg text-gray-600">
                By combining the latest advances in computer vision and machine learning with 
                deep agricultural expertise, we're building tools that can help farmers make 
                informed decisions about crop health and treatment strategies.
              </p>
            </motion.div>
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.6, delay: 0.2 }}
              className="relative"
            >
              <div className="bg-primary-100 rounded-lg p-8">
                <Leaf className="h-16 w-16 text-primary-600 mx-auto mb-4" />
                <h3 className="text-xl font-semibold text-center mb-4">Empowering Farmers</h3>
                <p className="text-gray-600 text-center">
                  From small-scale farmers to large agricultural operations, 
                  AGRO-C provides the tools needed to protect crops and ensure food security.
                </p>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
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

      {/* Stats Section */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              Performance Metrics
            </h2>
            <p className="text-xl text-gray-600">
              Our system delivers reliable results with industry-leading performance.
            </p>
          </div>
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
                <div className="text-lg font-medium text-gray-900 mb-1">
                  {stat.label}
                </div>
                <div className="text-sm text-gray-600">
                  {stat.description}
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Team Section */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              Our Team
            </h2>
            <p className="text-xl text-gray-600 max-w-2xl mx-auto">
              AGRO-C is built by a multidisciplinary team of experts in AI, agriculture, and software engineering.
            </p>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {team.map((member, index) => (
              <motion.div
                key={member.name}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: index * 0.1 }}
                className="card text-center"
              >
                <h3 className="text-xl font-semibold text-gray-900 mb-2">
                  {member.name}
                </h3>
                <p className="text-primary-600 font-medium mb-3">
                  {member.role}
                </p>
                <p className="text-gray-600">
                  {member.description}
                </p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Technology Section */}
      <section className="py-20 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-12 items-center">
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.6 }}
            >
              <h2 className="text-3xl font-bold text-gray-900 mb-6">Technology Stack</h2>
              <div className="space-y-4">
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">Machine Learning</h3>
                  <p className="text-gray-600">
                    PyTorch-based deep learning models with EfficientNet architecture, 
                    trained on extensive plant disease datasets.
                  </p>
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">Backend</h3>
                  <p className="text-gray-600">
                    FastAPI-based REST API with PostgreSQL database, Redis caching, 
                    and S3-compatible storage for scalable performance.
                  </p>
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">Frontend</h3>
                  <p className="text-gray-600">
                    Modern React application with TypeScript, Tailwind CSS, and 
                    responsive design for optimal user experience.
                  </p>
                </div>
                <div>
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">Infrastructure</h3>
                  <p className="text-gray-600">
                    Docker containerization with Kubernetes orchestration, 
                    Prometheus monitoring, and Grafana visualization.
                  </p>
                </div>
              </div>
            </motion.div>
            <motion.div
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.6, delay: 0.2 }}
              className="bg-gray-100 rounded-lg p-8"
            >
              <h3 className="text-xl font-semibold mb-4">Key Technologies</h3>
              <div className="grid grid-cols-2 gap-4">
                <div className="bg-white rounded-lg p-4 text-center">
                  <div className="text-2xl font-bold text-primary-600 mb-1">PyTorch</div>
                  <div className="text-sm text-gray-600">Deep Learning</div>
                </div>
                <div className="bg-white rounded-lg p-4 text-center">
                  <div className="text-2xl font-bold text-primary-600 mb-1">FastAPI</div>
                  <div className="text-sm text-gray-600">Backend API</div>
                </div>
                <div className="bg-white rounded-lg p-4 text-center">
                  <div className="text-2xl font-bold text-primary-600 mb-1">React</div>
                  <div className="text-sm text-gray-600">Frontend</div>
                </div>
                <div className="bg-white rounded-lg p-4 text-center">
                  <div className="text-2xl font-bold text-primary-600 mb-1">Docker</div>
                  <div className="text-sm text-gray-600">Containerization</div>
                </div>
              </div>
            </motion.div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-primary-600">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl md:text-4xl font-bold text-white mb-4">
            Ready to Get Started?
          </h2>
          <p className="text-xl text-primary-100 mb-8 max-w-2xl mx-auto">
            Join thousands of farmers who trust AGRO-C for accurate plant disease detection 
            and treatment recommendations.
          </p>
          <a
            href="/upload"
            className="bg-white text-primary-600 hover:bg-gray-100 font-medium py-3 px-8 rounded-lg transition-colors duration-200 inline-flex items-center space-x-2"
          >
            <Leaf className="h-5 w-5" />
            <span>Start Detection</span>
          </a>
        </div>
      </section>
    </div>
  )
}

export default AboutPage 