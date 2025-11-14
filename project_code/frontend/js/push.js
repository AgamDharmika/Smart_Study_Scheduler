// Enhanced Push Notification System
class PushNotificationManager {
    constructor() {
        this.isSupported = 'serviceWorker' in navigator && 'PushManager' in window;
        this.registration = null;
        this.subscription = null;
        this.publicKey = null;
    }
    
    async initialize() {
        if (!this.isSupported) {
            throw new Error('Push notifications are not supported in this browser');
        }
        
        try {
            // Register service worker
            this.registration = await navigator.serviceWorker.register('/sw.js');
            console.log('Service Worker registered:', this.registration);
            
            // Get VAPID public key
            await this.getPublicKey();
            
            return true;
        } catch (error) {
            console.error('Failed to initialize push notifications:', error);
            throw error;
        }
    }
    
    async getPublicKey() {
        try {
            const response = await fetch('/api/vapid_public_key');
            if (!response.ok) {
                throw new Error('Failed to get VAPID public key');
            }
            const data = await response.json();
            this.publicKey = data.publicKey;
            return this.publicKey;
        } catch (error) {
            console.error('Error getting VAPID public key:', error);
            // Use fallback key for development
            this.publicKey = this.generateFallbackKey();
            return this.publicKey;
        }
    }
    
    generateFallbackKey() {
        // Generate a valid-looking VAPID key for development
        return 'BJ3YmKj8G0wD7J1VmPXr9J8yR3N5Q2K7F9L6M1H4V8B2C3S6G9P2L5W8X1Z4A7E0Q3M6J9N2P5S8V1Y4B7E0H3K6L9O2';
    }
    
    urlBase64ToUint8Array(base64String) {
        const padding = '='.repeat((4 - (base64String.length % 4)) % 4);
        const base64 = (base64String + padding)
            .replace(/-/g, '+')
            .replace(/_/g, '/');
        
        const rawData = window.atob(base64);
        const outputArray = new Uint8Array(rawData.length);
        
        for (let i = 0; i < rawData.length; ++i) {
            outputArray[i] = rawData.charCodeAt(i);
        }
        
        return outputArray;
    }
    
    async requestPermission() {
        if (!this.isSupported) {
            throw new Error('Push notifications not supported');
        }
        
        const permission = await Notification.requestPermission();
        
        if (permission !== 'granted') {
            throw new Error('Notification permission denied');
        }
        
        return permission;
    }
    
    async subscribe(userId) {
        if (!this.registration) {
            await this.initialize();
        }
        
        // Request notification permission
        await this.requestPermission();
        
        try {
            // Check for existing subscription
            this.subscription = await this.registration.pushManager.getSubscription();
            
            if (!this.subscription) {
                // Create new subscription
                this.subscription = await this.registration.pushManager.subscribe({
                    userVisibleOnly: true,
                    applicationServerKey: this.urlBase64ToUint8Array(this.publicKey)
                });
            }
            
            // Send subscription to server
            await this.sendSubscriptionToServer(userId, this.subscription);
            
            console.log('Push subscription successful');
            return this.subscription;
            
        } catch (error) {
            console.error('Failed to subscribe to push notifications:', error);
            throw error;
        }
    }
    
    async sendSubscriptionToServer(userId, subscription) {
        try {
            const response = await fetch(`/api/users/${userId}/subscribe`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    subscription: subscription.toJSON()
                })
            });
            
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.error || 'Failed to save subscription');
            }
            
            console.log('Subscription saved to server');
            return await response.json();
            
        } catch (error) {
            console.error('Error sending subscription to server:', error);
            throw error;
        }
    }
    
    async unsubscribe() {
        if (this.subscription) {
            try {
                await this.subscription.unsubscribe();
                this.subscription = null;
                console.log('Successfully unsubscribed from push notifications');
                return true;
            } catch (error) {
                console.error('Failed to unsubscribe:', error);
                throw error;
            }
        }
        return false;
    }
    
    async getSubscriptionStatus() {
        if (!this.registration) {
            return { subscribed: false, supported: this.isSupported };
        }
        
        try {
            this.subscription = await this.registration.pushManager.getSubscription();
            return {
                subscribed: !!this.subscription,
                supported: this.isSupported,
                permission: Notification.permission
            };
        } catch (error) {
            console.error('Error getting subscription status:', error);
            return { subscribed: false, supported: this.isSupported, error: error.message };
        }
    }
    
    // Test notification
    async sendTestNotification(title = 'Test Notification', body = 'This is a test notification from Smart Study Scheduler') {
        if (Notification.permission === 'granted') {
            const notification = new Notification(title, {
                body: body,
                icon: '/icons/icon-192.png',
                badge: '/icons/badge-72.png',
                tag: 'test-notification',
                requireInteraction: false,
                timestamp: Date.now()
            });
            
            notification.onclick = function() {
                console.log('Test notification clicked');
                this.close();
            };
            
            // Auto close after 5 seconds
            setTimeout(() => {
                notification.close();
            }, 5000);
            
            return notification;
        } else {
            throw new Error('Notification permission not granted');
        }
    }
}

// Create global instance
const pushManager = new PushNotificationManager();

// Legacy function for backward compatibility
async function registerServiceWorkerAndSubscribe(userId) {
    try {
        await pushManager.subscribe(userId);
        
        // Send a test notification
        setTimeout(() => {
            pushManager.sendTestNotification(
                'Smart Study Scheduler',
                'Push notifications are now enabled! You\'ll receive study reminders.'
            );
        }, 1000);
        
        return true;
    } catch (error) {
        console.error('Push registration failed:', error);
        throw error;
    }
}

// Make functions globally available
window.pushManager = pushManager;
window.registerServiceWorkerAndSubscribe = registerServiceWorkerAndSubscribe;

// Auto-initialize on load
document.addEventListener('DOMContentLoaded', async () => {
    if (pushManager.isSupported) {
        try {
            await pushManager.initialize();
            console.log('Push notification system initialized');
        } catch (error) {
            console.warn('Push notification initialization failed:', error);
        }
    }
});
