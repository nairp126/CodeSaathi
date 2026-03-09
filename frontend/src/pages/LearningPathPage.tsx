import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import { useToast } from '../hooks/useToast'
import './LearningPathPage.css'

interface Module {
  module_id: string
  week_number: number
  title: string
  topics: string[]
  completed: boolean
  completion_date?: string
  assessment: {
    assessment_id: string
    passing_score: number
    user_score?: number
  }
  projects: Array<{
    project_id: string
    title: string
    description: string
    difficulty: string
    estimated_hours: number
  }>
  resources: Array<{
    resource_id: string
    title: string
    type: string
    url: string
  }>
}

interface LearningPath {
  path_id: string
  target_skill: string
  current_level: string
  duration_weeks: number
  created_at: string
  overall_progress: number
  modules: Module[]
}

const LearningPathPage = () => {
  const [targetSkill, setTargetSkill] = useState('')
  const [currentLevel, setCurrentLevel] = useState('beginner')
  const [language] = useState('en') // Fixed to English - translation coming soon
  const [hoursPerWeek, setHoursPerWeek] = useState(10)
  const [loading, setLoading] = useState(false)
  const [polling, setPolling] = useState(false)
  const [pollingStatus, setPollingStatus] = useState('')
  const [learningPath, setLearningPath] = useState<LearningPath | null>(null)
  const [selectedModule, setSelectedModule] = useState<Module | null>(null)
  const [userPaths, setUserPaths] = useState<LearningPath[]>([])
  const [showCreateForm, setShowCreateForm] = useState(true)
  
  const navigate = useNavigate()
  const { user } = useAuth()
  const { showToast } = useToast()

  useEffect(() => {
    if (user) {
      // Load paths from localStorage
      const storedPaths = JSON.parse(localStorage.getItem('learning_paths') || '[]')
      console.log('Loaded paths from localStorage:', storedPaths)
      setUserPaths(storedPaths)
    }
  }, [user])

  // Reload paths when showing the create form
  useEffect(() => {
    if (showCreateForm && user) {
      const storedPaths = JSON.parse(localStorage.getItem('learning_paths') || '[]')
      console.log('Reloading paths on form show:', storedPaths)
      setUserPaths(storedPaths)
    }
  }, [showCreateForm, user])

  const loadUserPaths = async () => {
    // Store path_id in localStorage when generated
    // For now, skip loading user paths to avoid 403 errors
    // This will be implemented when backend adds GET /learning-path endpoint
    setUserPaths([])
  }

  const pollForCompletion = async (pathId: string, maxAttempts: number = 30) => {
    const token = localStorage.getItem('id_token')
    if (!token) return

    setPolling(true)
    setPollingStatus('Generating your personalized learning path...')

    for (let attempt = 0; attempt < maxAttempts; attempt++) {
      try {
        await new Promise(resolve => setTimeout(resolve, 2000)) // Wait 2 seconds between polls
        
        // Update status message based on attempt
        if (attempt < 5) {
          setPollingStatus('Analyzing your skill level and goals...')
        } else if (attempt < 15) {
          setPollingStatus('Creating 12-week curriculum with AI...')
        } else if (attempt < 25) {
          setPollingStatus('Adding projects and resources...')
        } else {
          setPollingStatus('Almost ready...')
        }
        
        const response = await fetch(
          `${import.meta.env.VITE_API_GATEWAY_URL}/learning-path/${pathId}`,
          {
            headers: {
              'Authorization': token,
              'Content-Type': 'application/json'
            }
          }
        )

        if (response.ok) {
          const data = await response.json()
          const pathData = data.data
          
          if (pathData.status === 'completed') {
            setLearningPath(pathData)
            setShowCreateForm(false)
            setPolling(false)
            setPollingStatus('')
            showToast('Learning path generated successfully!', 'success')
            
            // Update localStorage with the full path
            const storedPaths = JSON.parse(localStorage.getItem('learning_paths') || '[]')
            const updatedPaths = storedPaths.map((p: any) => 
              p.path_id === pathId ? { ...p, overall_progress: pathData.overall_progress || 0 } : p
            )
            localStorage.setItem('learning_paths', JSON.stringify(updatedPaths))
            setUserPaths(updatedPaths)
            
            return
          } else if (pathData.status === 'failed') {
            setPolling(false)
            setPollingStatus('')
            showToast('Failed to generate learning path. Please try again.', 'error')
            return
          }
          // If status is 'queued' or 'processing', continue polling
        }
      } catch (error) {
        console.error('Error polling for completion:', error)
      }
    }
    
    // Max attempts reached
    setPolling(false)
    setPollingStatus('')
    showToast('Learning path generation is taking longer than expected. Please check back later.', 'warning')
  }

  const handleGeneratePath = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!targetSkill.trim()) {
      showToast('Please enter a target skill', 'error')
      return
    }

    if (!user) {
      showToast('Please login to generate a learning path', 'error')
      navigate('/login')
      return
    }

    setLoading(true)

    try {
      const token = localStorage.getItem('id_token')
      
      if (!token) {
        navigate('/login')
        return
      }

      const requestBody = {
        user_id: user.user_id,
        target_skill: targetSkill,
        current_level: currentLevel,
        language: language,
        hours_per_week: hoursPerWeek
      }
      
      console.log('Sending request:', requestBody)

      const response = await fetch(`${import.meta.env.VITE_API_GATEWAY_URL}/learning-path`, {
        method: 'POST',
        headers: {
          'Authorization': token,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(requestBody)
      })

      console.log('Response status:', response.status)
      
      let data
      try {
        data = await response.json()
        console.log('Response data:', data)
      } catch (e) {
        console.error('Failed to parse response:', e)
        showToast('Invalid response from server', 'error')
        return
      }

      if (response.status === 202) {
        // Async processing started
        const pathId = data.data.path_id
        
        // Store path_id in localStorage for later access
        const storedPaths = JSON.parse(localStorage.getItem('learning_paths') || '[]')
        storedPaths.push({
          path_id: pathId,
          user_id: user.user_id,
          target_skill: targetSkill,
          current_level: currentLevel,
          created_at: new Date().toISOString()
        })
        localStorage.setItem('learning_paths', JSON.stringify(storedPaths))
        
        showToast('Request submitted! Generating your learning path...', 'info')
        
        // Poll for completion
        pollForCompletion(pathId)
      } else if (response.ok) {
        // Immediate response (shouldn't happen with async, but handle it)
        setLearningPath(data.data)
        setShowCreateForm(false)
        showToast('Learning path generated successfully!', 'success')
        loadUserPaths()
      } else {
        showToast(data.error?.message || 'Failed to generate learning path', 'error')
      }
    } catch (error) {
      console.error('Error:', error)
      showToast('An error occurred. Please try again.', 'error')
    } finally {
      setLoading(false)
    }
  }

  const handleModuleClick = (module: Module) => {
    setSelectedModule(module)
  }

  const handleCompleteModule = async (moduleId: string, score: number) => {
    if (!user) {
      showToast('Please login to update progress', 'error')
      navigate('/login')
      return
    }

    try {
      const token = localStorage.getItem('id_token')
      
      if (!token) {
        navigate('/login')
        return
      }

      const response = await fetch(`${import.meta.env.VITE_API_GATEWAY_URL}/progress`, {
        method: 'POST',
        headers: {
          'Authorization': token,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          user_id: user.user_id,
          module_id: moduleId,
          completed: true,
          assessment_score: score
        })
      })

      if (response.ok) {
        showToast('Progress updated successfully!', 'success')
        // Refresh learning path by fetching from API
        if (learningPath) {
          try {
            const pathResponse = await fetch(
              `${import.meta.env.VITE_API_GATEWAY_URL}/learning-path/${learningPath.path_id}`,
              {
                headers: {
                  'Authorization': token,
                  'Content-Type': 'application/json'
                }
              }
            )
            
            if (pathResponse.ok) {
              const pathData = await pathResponse.json()
              setLearningPath(pathData.data)
            }
          } catch (error) {
            console.error('Error refreshing learning path:', error)
          }
        }
      } else {
        showToast('Failed to update progress', 'error')
      }
    } catch (error) {
      console.error('Error:', error)
      showToast('An error occurred', 'error')
    }
  }

  const loadExistingPath = async (pathInfo: { path_id: string, target_skill: string, current_level: string, user_id?: string }) => {
    // Fetch the full learning path from the API
    try {
      setLoading(true)
      const token = localStorage.getItem('id_token')
      if (!token) {
        navigate('/login')
        return
      }

      const response = await fetch(
        `${import.meta.env.VITE_API_GATEWAY_URL}/learning-path/${pathInfo.path_id}`,
        {
          headers: {
            'Authorization': token,
            'Content-Type': 'application/json'
          }
        }
      )

      if (response.ok) {
        const data = await response.json()
        setLearningPath(data.data)
        setShowCreateForm(false)
      } else if (response.status === 404) {
        showToast('Learning path not found. It may have been deleted or expired.', 'error')
        // Remove from localStorage
        const storedPaths = JSON.parse(localStorage.getItem('learning_paths') || '[]')
        const updatedPaths = storedPaths.filter((p: any) => p.path_id !== pathInfo.path_id)
        localStorage.setItem('learning_paths', JSON.stringify(updatedPaths))
        setUserPaths(updatedPaths)
      } else {
        showToast('Failed to load learning path', 'error')
      }
    } catch (error) {
      console.error('Error loading path:', error)
      showToast('An error occurred while loading the path', 'error')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="learning-path-page">
      <div className="page-header">
        <h1>🎓 Learning Path</h1>
        <p>Generate personalized 12-week learning paths</p>
        {/* Debug info */}
        <div style={{ fontSize: '0.8rem', color: '#666', marginTop: '0.5rem' }}>
          Stored paths: {userPaths.length} | 
          <button 
            onClick={() => {
              const paths = JSON.parse(localStorage.getItem('learning_paths') || '[]')
              console.log('localStorage paths:', paths)
              alert(`Found ${paths.length} paths in localStorage. Check console for details.`)
              setUserPaths(paths)
            }}
            style={{ marginLeft: '0.5rem', padding: '0.25rem 0.5rem', fontSize: '0.8rem' }}
          >
            Reload Paths
          </button>
        </div>
      </div>

      {showCreateForm ? (
        <div className="create-path-section">
          <form onSubmit={handleGeneratePath} className="path-form">
            <div className="form-group">
              <label htmlFor="targetSkill">Target Skill *</label>
              <input
                type="text"
                id="targetSkill"
                value={targetSkill}
                onChange={(e) => setTargetSkill(e.target.value)}
                placeholder="e.g., Python, React, Data Structures"
                required
              />
            </div>

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="currentLevel">Current Level *</label>
                <select
                  id="currentLevel"
                  value={currentLevel}
                  onChange={(e) => setCurrentLevel(e.target.value)}
                >
                  <option value="beginner">Beginner</option>
                  <option value="intermediate">Intermediate</option>
                  <option value="advanced">Advanced</option>
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="language">
                  Language * 
                  <span className="coming-soon-badge">English Only (Translation Coming Soon)</span>
                </label>
                <select
                  id="language"
                  value={language}
                  disabled
                  className="disabled-select"
                >
                  <option value="en">English</option>
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="hoursPerWeek">Hours/Week</label>
                <input
                  type="number"
                  id="hoursPerWeek"
                  value={hoursPerWeek}
                  onChange={(e) => setHoursPerWeek(parseInt(e.target.value))}
                  min="1"
                  max="40"
                />
              </div>
            </div>

            <button type="submit" className="generate-btn" disabled={loading || polling}>
              {loading ? (
                <>
                  <span className="spinner"></span>
                  Submitting Request...
                </>
              ) : polling ? (
                <>
                  <span className="spinner"></span>
                  Generating Path...
                </>
              ) : (
                'Generate Learning Path'
              )}
            </button>
          </form>

          {polling && (
            <div className="polling-status">
              <div className="status-card">
                <div className="status-icon">
                  <span className="spinner-large"></span>
                </div>
                <h3>Creating Your Learning Path</h3>
                <p className="status-message">{pollingStatus}</p>
                <div className="progress-dots">
                  <span className="dot"></span>
                  <span className="dot"></span>
                  <span className="dot"></span>
                </div>
                <p className="status-info">This usually takes 30-60 seconds</p>
              </div>
            </div>
          )}

          {userPaths.length > 0 && (
            <div className="existing-paths">
              <h3>Your Learning Paths</h3>
              <div className="paths-grid">
                {userPaths.map((pathInfo: any) => (
                  <div key={pathInfo.path_id} className="path-card" onClick={() => loadExistingPath(pathInfo)}>
                    <h4>{pathInfo.target_skill}</h4>
                    <p className="level">{pathInfo.current_level}</p>
                    <p className="created-date">Created: {new Date(pathInfo.created_at).toLocaleDateString()}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      ) : learningPath && (
        <div className="path-view">
          <div className="path-header">
            <button className="back-btn" onClick={() => setShowCreateForm(true)}>
              ← Back
            </button>
            <div className="path-info">
              <h2>{learningPath.target_skill}</h2>
              <p>Level: {learningPath.current_level} | Duration: {learningPath.duration_weeks} weeks</p>
              <div className="overall-progress">
                <div className="progress-bar">
                  <div className="progress-fill" style={{ width: `${learningPath.overall_progress}%` }}></div>
                </div>
                <span>{Math.round(learningPath.overall_progress)}% Complete</span>
              </div>
            </div>
          </div>

          <div className="modules-grid">
            {learningPath.modules.map((module) => (
              <div
                key={module.module_id}
                className={`module-card ${module.completed ? 'completed' : ''}`}
                onClick={() => handleModuleClick(module)}
              >
                <div className="module-header">
                  <span className="week-number">Week {module.week_number}</span>
                  {module.completed && <span className="completed-badge">✓</span>}
                </div>
                <h3>{module.title}</h3>
                <p className="topics-count">{module.topics.length} topics</p>
                {module.assessment.user_score !== undefined && (
                  <p className="score">Score: {module.assessment.user_score}%</p>
                )}
              </div>
            ))}
          </div>

          {selectedModule && (
            <div className="module-modal" onClick={() => setSelectedModule(null)}>
              <div className="modal-content" onClick={(e) => e.stopPropagation()}>
                <button className="close-btn" onClick={() => setSelectedModule(null)}>×</button>
                <h2>Week {selectedModule.week_number}: {selectedModule.title}</h2>
                
                <div className="module-section">
                  <h3>📚 Topics</h3>
                  <ul>
                    {selectedModule.topics.map((topic, idx) => (
                      <li key={idx}>{topic}</li>
                    ))}
                  </ul>
                </div>

                <div className="module-section">
                  <h3>💻 Projects</h3>
                  {selectedModule.projects.map((project) => (
                    <div key={project.project_id} className="project-card">
                      <h4>{project.title}</h4>
                      <p>{project.description}</p>
                      <div className="project-meta">
                        <span className={`difficulty ${project.difficulty}`}>{project.difficulty}</span>
                        <span>{project.estimated_hours}h</span>
                      </div>
                    </div>
                  ))}
                </div>

                <div className="module-section">
                  <h3>📖 Resources</h3>
                  {selectedModule.resources.map((resource) => (
                    <a
                      key={resource.resource_id}
                      href={resource.url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="resource-link"
                    >
                      <span className="resource-type">{resource.type}</span>
                      {resource.title}
                    </a>
                  ))}
                </div>

                {!selectedModule.completed && (
                  <div className="module-actions">
                    <button
                      className="complete-btn"
                      onClick={() => {
                        const score = prompt('Enter your assessment score (0-100):')
                        if (score) {
                          handleCompleteModule(selectedModule.module_id, parseFloat(score))
                          setSelectedModule(null)
                        }
                      }}
                    >
                      Mark as Complete
                    </button>
                  </div>
                )}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default LearningPathPage
