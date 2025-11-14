// Smart Study Scheduler - Main UI Controller
class SmartStudyApp {
    constructor() {
        this.currentUser = null;
        this.topics = [];
        this.todayTopics = [];
        this.isLoading = false;
        
        this.init();
    }
    
    async init() {
        console.log('Initializing Smart Study Scheduler...');
        
        // Load existing user if available
        await this.loadCurrentUser();
        
        // Attach event listeners
        this.attachEventListeners();
        
        // Initialize UI state
        this.updateUI();
        
        console.log('Smart Study Scheduler initialized successfully');
    }
    
    async loadCurrentUser() {
        const userId = localStorage.getItem('smart_user_id') || localStorage.getItem('userId');
        if (userId) {
            try {
                const response = await this.apiCall(`/api/users/${userId}`, 'GET');
                if (response.success) {
                    this.currentUser = { id: parseInt(userId), ...response.user };
                    
                    // Sync profile system data
                    localStorage.setItem('userId', this.currentUser.id.toString());
                    localStorage.setItem('userName', this.currentUser.name);
                    if (this.currentUser.email) {
                        localStorage.setItem('userEmail', this.currentUser.email);
                    }
                    
                    await this.loadUserData();
                }
            } catch (error) {
                console.warn('Failed to load user data:', error);
                localStorage.removeItem('smart_user_id');
                localStorage.removeItem('userId');
                localStorage.removeItem('userName');
                localStorage.removeItem('userEmail');
            }
        }
    }
    
    async loadUserData() {
        if (!this.currentUser) return;
        
        try {
            // Load user topics
            const topicsResponse = await this.apiCall(`/api/users/${this.currentUser.id}/topics`, 'GET');
            if (topicsResponse.success) {
                this.topics = topicsResponse.topics;
            }
            
            // Load today's revisions
            const todayResponse = await this.apiCall(`/api/users/${this.currentUser.id}/topics/today`, 'GET');
            if (todayResponse.success) {
                this.todayTopics = todayResponse.topics;
            }
        } catch (error) {
            console.error('Failed to load user data:', error);
            this.showNotification('Failed to load user data', 'error');
        }
    }
    
    attachEventListeners() {
        // User creation
        const createUserBtn = document.getElementById('createUserBtn');
        if (createUserBtn && !createUserBtn.hasAttribute('data-custom-handler')) {
            createUserBtn.addEventListener('click', () => this.handleCreateUser());
        }
        
        // Push notifications
        const enablePushBtn = document.getElementById('enablePushBtn');
        if (enablePushBtn) {
            enablePushBtn.addEventListener('click', () => this.handleEnablePush());
        }
        
        // Topic creation (dashboard)
        const createTopicBtn = document.getElementById('createTopicBtn');
        if (createTopicBtn) {
            createTopicBtn.addEventListener('click', () => this.handleCreateTopic());
        }
        
        // Form submissions on Enter key
        this.handleFormSubmissions();
    }
    
    handleFormSubmissions() {
        // User form
        const nameInput = document.getElementById('name');
        const emailInput = document.getElementById('email');
        if (nameInput && emailInput) {
            [nameInput, emailInput].forEach(input => {
                input.addEventListener('keypress', (e) => {
                    if (e.key === 'Enter') {
                        this.handleCreateUser();
                    }
                });
            });
        }
        
        // Topic form
        const topicNameInput = document.getElementById('topicName');
        const topicDifficultyInput = document.getElementById('topicDifficulty');
        if (topicNameInput && topicDifficultyInput) {
            [topicNameInput, topicDifficultyInput].forEach(input => {
                input.addEventListener('keypress', (e) => {
                    if (e.key === 'Enter') {
                        this.handleCreateTopic();
                    }
                });
            });
        }
    }
    
    async handleCreateUser() {
        const nameEl = document.getElementById('name');
        const emailEl = document.getElementById('email');
        
        if (!nameEl) return;
        
        const name = nameEl.value.trim();
        const email = emailEl ? emailEl.value.trim() : '';
        
        if (!name) {
            this.showNotification('Please enter your name', 'error');
            nameEl.focus();
            return;
        }
        
        if (this.isLoading) return;
        
        try {
            this.setLoading(true);
            
            const response = await this.apiCall('/api/create_user', 'POST', {
                name: name,
                email: email || undefined
            });
            
            if (response.success) {
                this.currentUser = response.user;
                localStorage.setItem('smart_user_id', this.currentUser.id.toString());
                
                // Store user data for profile system
                localStorage.setItem('userId', this.currentUser.id.toString());
                localStorage.setItem('userName', this.currentUser.name);
                if (this.currentUser.email) {
                    localStorage.setItem('userEmail', this.currentUser.email);
                }
                
                this.showNotification(`Welcome, ${name}! User created successfully.`, 'success');
                this.updateUI();
                
                // Dispatch event for profile system
                document.dispatchEvent(new CustomEvent('userLoggedIn', {
                    detail: { 
                        userId: this.currentUser.id,
                        userName: this.currentUser.name,
                        userEmail: this.currentUser.email 
                    }
                }));
                
                // Clear form
                nameEl.value = '';
                if (emailEl) emailEl.value = '';
                
            } else {
                throw new Error(response.error || 'Failed to create user');
            }
            
        } catch (error) {
            console.error('Error creating user:', error);
            this.showNotification('Failed to create user: ' + error.message, 'error');
        } finally {
            this.setLoading(false);
        }
    }
    
    async handleCreateTopic() {
        if (!this.currentUser) {
            this.showNotification('Please create a user account first', 'error');
            return;
        }
        
        const nameEl = document.getElementById('topicName');
        const difficultyEl = document.getElementById('topicDifficulty');
        const descriptionEl = document.getElementById('topicDescription');
        
        if (!nameEl) return;
        
        const name = nameEl.value.trim();
        const difficulty = difficultyEl ? parseInt(difficultyEl.value) || 3 : 3;
        const description = descriptionEl ? descriptionEl.value.trim() : '';
        
        if (!name) {
            this.showNotification('Please enter a topic name', 'error');
            nameEl.focus();
            return;
        }
        
        if (difficulty < 1 || difficulty > 5) {
            this.showNotification('Difficulty must be between 1 and 5', 'error');
            if (difficultyEl) difficultyEl.focus();
            return;
        }
        
        if (this.isLoading) return;
        
        try {
            this.setLoading(true);
            
            const response = await this.apiCall('/api/topics', 'POST', {
                user_id: this.currentUser.id,
                name: name,
                description: description || undefined,
                difficulty: difficulty
            });
            
            if (response.success) {
                this.showNotification('Topic created successfully!', 'success');
                
                // Clear form
                nameEl.value = '';
                if (difficultyEl) difficultyEl.value = '3';
                if (descriptionEl) descriptionEl.value = '';
                
                // Reload data
                await this.loadUserData();
                this.updateUI();
                
            } else {
                throw new Error(response.error || 'Failed to create topic');
            }
            
        } catch (error) {
            console.error('Error creating topic:', error);
            this.showNotification('Failed to create topic: ' + error.message, 'error');
        } finally {
            this.setLoading(false);
        }
    }
    
    async handleMarkRevised(topicId, studyTime, performanceScore = null) {
        if (!this.currentUser || this.isLoading) return;
        
        try {
            this.setLoading(true);
            
            const response = await this.apiCall(`/api/topics/${topicId}/revise`, 'POST', {
                user_id: this.currentUser.id,
                study_time: studyTime,
                performance_score: performanceScore
            });
            
            if (response.success) {
                this.showNotification('Topic marked as revised!', 'success');
                
                // Reload data
                await this.loadUserData();
                this.updateUI();
                
            } else {
                throw new Error(response.error || 'Failed to mark as revised');
            }
            
        } catch (error) {
            console.error('Error marking topic as revised:', error);
            this.showNotification('Failed to mark as revised: ' + error.message, 'error');
        } finally {
            this.setLoading(false);
        }
    }
    
    async handleEnablePush() {
        if (!this.currentUser) {
            this.showNotification('Please create a user account first', 'error');
            return;
        }
        
        try {
            if (!('Notification' in window)) {
                throw new Error('This browser does not support notifications');
            }
            
            const permission = await Notification.requestPermission();
            if (permission !== 'granted') {
                throw new Error('Notification permission denied');
            }
            
            // Register service worker and get subscription
            if (window.registerServiceWorkerAndSubscribe) {
                await window.registerServiceWorkerAndSubscribe(this.currentUser.id);
                this.showNotification('Push notifications enabled!', 'success');
            } else {
                throw new Error('Push notification system not available');
            }
            
        } catch (error) {
            console.error('Error enabling push notifications:', error);
            this.showNotification('Failed to enable push notifications: ' + error.message, 'error');
        }
    }
    
    updateUI() {
        // Update user display
        const userDisplayEl = document.getElementById('useridDisplay');
        if (userDisplayEl) {
            if (this.currentUser) {
                userDisplayEl.textContent = `User: ${this.currentUser.name} (ID: ${this.currentUser.id})`;
                userDisplayEl.className = 'text-green-600 font-medium';
            } else {
                userDisplayEl.textContent = 'No user logged in';
                userDisplayEl.className = 'text-gray-500';
            }
        }
        
        // Update today's revisions
        this.updateTodayTopics();
        
        // Update all topics (if on dashboard)
        this.updateAllTopics();
        
        // Update loading states
        this.updateLoadingStates();
    }
    
    updateTodayTopics() {
        const containerEl = document.getElementById('todayList');
        if (!containerEl) return;
        
        if (!this.currentUser) {
            containerEl.innerHTML = '<div class="text-gray-500 p-4">Please create a user account first</div>';
            return;
        }
        
        if (this.todayTopics.length === 0) {
            containerEl.innerHTML = `
                <div class="text-center p-8">
                    <div class="text-gray-400 text-lg mb-2">🎉</div>
                    <div class="text-gray-500">No revisions due today!</div>
                    <div class="text-sm text-gray-400 mt-1">Great job staying on top of your studies</div>
                </div>
            `;
            return;
        }
        
        const html = this.todayTopics.map(topic => `
            <div class="bg-white border rounded-lg p-4 mb-3 shadow-sm hover:shadow-md transition-shadow">
                <div class="flex justify-between items-center">
                    <div class="flex-1">
                        <h3 class="font-semibold text-gray-800 mb-1">${this.escapeHtml(topic.name)}</h3>
                        ${topic.description ? `<p class="text-sm text-gray-600 mb-2">${this.escapeHtml(topic.description)}</p>` : ''}
                        <div class="flex items-center space-x-4 text-xs text-gray-500">
                            <span class="flex items-center">
                                <span class="w-2 h-2 rounded-full bg-orange-400 mr-1"></span>
                                Difficulty: ${topic.difficulty}/5
                            </span>
                            <span class="flex items-center">
                                <span class="w-2 h-2 rounded-full bg-blue-400 mr-1"></span>
                                Revisions: ${topic.revision_count}
                            </span>
                            <span class="flex items-center">
                                <span class="w-2 h-2 rounded-full bg-green-400 mr-1"></span>
                                Retention: ${Math.round(topic.retention_score * 100)}%
                            </span>
                        </div>
                    </div>
                    <div class="ml-4 flex items-center space-x-2">
                        <div class="text-right">
                            <label class="block text-xs text-gray-500 mb-1">Study Time (hours)</label>
                            <input type="number" id="studyTime_${topic.id}" 
                                   min="0.1" max="24" step="0.1" value="1.0"
                                   class="w-20 px-2 py-1 text-sm border rounded focus:ring-2 focus:ring-blue-500 focus:border-blue-500">
                        </div>
                        <button onclick="app.showRevisionModal(${topic.id})" 
                                class="px-4 py-2 bg-green-600 hover:bg-green-700 text-white text-sm rounded transition-colors">
                            Mark Done
                        </button>
                    </div>
                </div>
            </div>
        `).join('');
        
        containerEl.innerHTML = html;
    }
    
    updateAllTopics() {
        const containerEl = document.getElementById('allTopicsList');
        if (!containerEl) return;
        
        if (!this.currentUser) {
            containerEl.innerHTML = '<div class="text-gray-500 p-4">Please create a user account first</div>';
            return;
        }
        
        if (this.topics.length === 0) {
            containerEl.innerHTML = `
                <div class="text-center p-8">
                    <div class="text-gray-400 text-2xl mb-2">📚</div>
                    <div class="text-gray-500">No topics yet</div>
                    <div class="text-sm text-gray-400 mt-1">Create your first study topic above</div>
                </div>
            `;
            return;
        }
        
        const html = this.topics.map(topic => {
            const nextRevision = new Date(topic.next_revision);
            const isOverdue = nextRevision < new Date();
            const daysUntil = Math.ceil((nextRevision - new Date()) / (1000 * 60 * 60 * 24));
            
            return `
                <div class="bg-white border rounded-lg p-4 mb-3 shadow-sm hover:shadow-md transition-shadow">
                    <div class="flex justify-between items-start">
                        <div class="flex-1">
                            <h3 class="font-semibold text-gray-800 mb-1">${this.escapeHtml(topic.name)}</h3>
                            ${topic.description ? `<p class="text-sm text-gray-600 mb-2">${this.escapeHtml(topic.description)}</p>` : ''}
                            <div class="flex items-center space-x-4 text-xs text-gray-500">
                                <span>Difficulty: ${topic.difficulty}/5</span>
                                <span>Revisions: ${topic.revision_count}</span>
                                <span>Total Study: ${topic.total_study_time}h</span>
                                <span>Retention: ${Math.round(topic.retention_score * 100)}%</span>
                            </div>
                        </div>
                        <div class="ml-4 text-right">
                            <div class="text-sm ${isOverdue ? 'text-red-600 font-medium' : 'text-gray-600'}">
                                ${isOverdue ? 'Overdue' : daysUntil === 0 ? 'Due today' : `${daysUntil} days`}
                            </div>
                            <div class="text-xs text-gray-400">
                                ${this.formatDate(nextRevision)}
                            </div>
                        </div>
                    </div>
                </div>
            `;
        }).join('');
        
        containerEl.innerHTML = html;
    }
    
    updateLoadingStates() {
        const buttons = document.querySelectorAll('button');
        buttons.forEach(button => {
            if (this.isLoading) {
                button.disabled = true;
                if (button.classList.contains('loading-target')) {
                    button.textContent = 'Loading...';
                }
            } else {
                button.disabled = false;
            }
        });
    }
    
    showRevisionModal(topicId) {
        const topic = this.todayTopics.find(t => t.id === topicId);
        if (!topic) return;
        
        const studyTimeEl = document.getElementById(`studyTime_${topicId}`);
        const studyTime = studyTimeEl ? parseFloat(studyTimeEl.value) || 1.0 : 1.0;
        
        if (studyTime <= 0) {
            this.showNotification('Please enter a valid study time', 'error');
            return;
        }
        
        // Simple confirmation for now, could be enhanced with a modal
        const performanceScore = prompt(
            `How well did you understand "${topic.name}"?\n` +
            'Enter a score from 0 to 1 (0 = didn\'t understand, 1 = perfect understanding)\n' +
            'Or leave empty for automatic assessment:'
        );
        
        let score = null;
        if (performanceScore !== null && performanceScore !== '') {
            score = parseFloat(performanceScore);
            if (isNaN(score) || score < 0 || score > 1) {
                this.showNotification('Performance score must be between 0 and 1', 'error');
                return;
            }
        }
        
        this.handleMarkRevised(topicId, studyTime, score);
    }
    
    async apiCall(endpoint, method = 'GET', data = null) {
        const url = endpoint.startsWith('http') ? endpoint : `${window.location.origin}${endpoint}`;
        
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json',
            }
        };
        
        if (data && (method === 'POST' || method === 'PUT')) {
            options.body = JSON.stringify(data);
        }
        
        const response = await fetch(url, options);
        
        if (!response.ok) {
            const errorData = await response.json().catch(() => ({ error: 'Network error' }));
            throw new Error(errorData.error || `HTTP ${response.status}`);
        }
        
        return await response.json();
    }
    
    setLoading(loading) {
        this.isLoading = loading;
        this.updateLoadingStates();
    }
    
    showNotification(message, type = 'info') {
        // Simple notification system - could be enhanced
        console.log(`${type.toUpperCase()}: ${message}`);
        
        if (type === 'error') {
            alert(`Error: ${message}`);
        } else if (type === 'success') {
            alert(`Success: ${message}`);
        } else {
            alert(message);
        }
    }
    
    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    formatDate(date) {
        return date.toLocaleDateString('en-US', {
            month: 'short',
            day: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });
    }
}

// Initialize app when DOM is loaded
let app;
document.addEventListener('DOMContentLoaded', () => {
    app = new SmartStudyApp();
});

// Make app globally available for onclick handlers
window.app = app;
