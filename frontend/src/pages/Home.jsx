import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import Header from '../components/Header';
import Footer from '../components/Footer';

export default function Home({ language, setLanguage }) {
  const [searchQuery, setSearchQuery] = useState('');
  const navigate = useNavigate();

  const handleSearch = (e) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate('/chat', { state: { initialQuestion: searchQuery } });
    }
  };

  const features = [
    {
      icon: 'fas fa-comments',
      title: 'Ask Questions',
      description: 'Get evidence-based answers about climate adaptation from IPCC reports, national plans, and scientific research.',
      link: '/chat',
      color: 'blue',
    },
    {
      icon: 'fas fa-map-marked-alt',
      title: 'Create Plans',
      description: 'Generate comprehensive climate adaptation plans tailored to your region, sector, and resources.',
      link: '/planning',
      color: 'green',
    },
    {
      icon: 'fas fa-hand-holding-usd',
      title: 'Find Funding',
      description: 'Match your adaptation project with relevant funding opportunities from GCF, Adaptation Fund, and more.',
      link: '/funding',
      color: 'purple',
    },
  ];

  const stats = [
    { value: '10', label: 'Languages Supported', color: 'blue' },
    { value: '500+', label: 'Climate Documents', color: 'green' },
    { value: '50+', label: 'Funding Sources', color: 'purple' },
    { value: '24/7', label: 'AI Assistance', color: 'orange' },
  ];

  const useCases = [
    {
      icon: 'fas fa-user-tie',
      title: 'Policymakers',
      description: 'Access comprehensive climate data and adaptation strategies to inform national planning.',
      color: 'blue',
    },
    {
      icon: 'fas fa-users',
      title: 'NGOs & Communities',
      description: 'Find funding opportunities and implement evidence-based adaptation projects.',
      color: 'green',
    },
    {
      icon: 'fas fa-seedling',
      title: 'Farmers & Local Leaders',
      description: 'Get practical adaptation advice in your local language for immediate action.',
      color: 'yellow',
    },
  ];

  return (
    <div className="bg-gradient-to-br from-blue-50 to-green-50 min-h-screen">
      <Header language={language} setLanguage={setLanguage} />
      
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Hero Section */}
        <div className="text-center mb-16">
          <h1 className="text-5xl md:text-6xl font-bold text-gray-900 mb-6">
            AI-Powered Climate Adaptation
            <span className="block bg-gradient-to-r from-blue-600 to-green-600 bg-clip-text text-transparent">
              for Developing Nations
            </span>
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto mb-8">
            Democratizing access to climate science, adaptation strategies, and funding opportunities 
            through intelligent AI agents. Available in 10 languages.
          </p>
          
          {/* Search Bar */}
          <div className="max-w-3xl mx-auto mb-12">
            <form onSubmit={handleSearch} className="relative">
              <input 
                type="text" 
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Ask me anything about climate adaptation..."
                className="w-full px-6 py-4 text-lg border-2 border-gray-300 rounded-full focus:border-blue-500 focus:ring-4 focus:ring-blue-100 focus:outline-none shadow-lg"
              />
              <button 
                type="submit"
                className="absolute right-2 top-2 px-6 py-2 bg-gradient-to-r from-blue-600 to-green-600 text-white rounded-full hover:shadow-lg transition-all"
              >
                <i className="fas fa-search mr-2"></i>
                Search
              </button>
            </form>
            <p className="text-sm text-gray-500 mt-3">
              <i className="fas fa-lightbulb text-yellow-500 mr-1"></i>
              Try: "What crops are drought-resistant for East Africa?" or "Find funding for water conservation"
            </p>
          </div>
        </div>

        {/* Feature Cards */}
        <div className="grid md:grid-cols-3 gap-8 mb-16">
          {features.map((feature, index) => (
            <Link
              key={index}
              to={feature.link}
              className={`bg-white rounded-2xl shadow-lg hover:shadow-xl transition-all p-8 border-2 border-transparent hover:border-${feature.color}-500 group`}
            >
              <div className={`w-16 h-16 bg-${feature.color}-100 rounded-xl flex items-center justify-center mb-6 group-hover:bg-${feature.color}-500 transition-all`}>
                <i className={`${feature.icon} text-${feature.color}-600 text-2xl group-hover:text-white`}></i>
              </div>
              <h3 className="text-2xl font-bold text-gray-900 mb-4">{feature.title}</h3>
              <p className="text-gray-600 mb-6">{feature.description}</p>
              <div className={`text-${feature.color}-600 font-semibold flex items-center group-hover:translate-x-2 transition-all`}>
                {feature.title === 'Ask Questions' && 'Start Chatting'}
                {feature.title === 'Create Plans' && 'Generate Plan'}
                {feature.title === 'Find Funding' && 'Search Funding'}
                <i className="fas fa-arrow-right ml-2"></i>
              </div>
            </Link>
          ))}
        </div>

        {/* Stats Section */}
        <div className="bg-white rounded-2xl shadow-lg p-8 mb-16">
          <div className="grid md:grid-cols-4 gap-8 text-center">
            {stats.map((stat, index) => (
              <div key={index}>
                <div className={`text-4xl font-bold text-${stat.color}-600 mb-2`}>
                  {stat.value}
                </div>
                <div className="text-gray-600">{stat.label}</div>
              </div>
            ))}
          </div>
        </div>

        {/* Use Cases */}
        <div className="mb-16">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">Who We Help</h2>
          <div className="grid md:grid-cols-3 gap-8">
            {useCases.map((useCase, index) => (
              <div key={index} className="bg-white rounded-xl p-6 shadow-md">
                <i className={`${useCase.icon} text-4xl text-${useCase.color}-600 mb-4`}></i>
                <h3 className="text-xl font-bold text-gray-900 mb-3">{useCase.title}</h3>
                <p className="text-gray-600">{useCase.description}</p>
              </div>
            ))}
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
}
