// Smart Study Scheduler Service Worker
const CACHE_NAME = 'smart-study-scheduler-v1';
const urlsToCache = [
    '/',
    '/dashboard.html',
    '/js/ui.js',
    '/js/push.js',
    'https://cdn.tailwindcss.com'
];

// Install event
self.addEventListener('install', function(event) {
    console.log('[SW] Install event');
    event.waitUntil(
        caches.open(CACHE_NAME)
            .then(function(cache) {
                console.log('[SW] Opened cache');
                return cache.addAll(urlsToCache);
            })
            .catch(function(error) {
                console.log('[SW] Cache install failed:', error);
            })
    );
});

// Activate event
self.addEventListener('activate', function(event) {
    console.log('[SW] Activate event');
    event.waitUntil(
        caches.keys().then(function(cacheNames) {
            return Promise.all(
                cacheNames.map(function(cacheName) {
                    if (cacheName !== CACHE_NAME) {
                        console.log('[SW] Deleting old cache:', cacheName);
                        return caches.delete(cacheName);
                    }
                })
            );
        })
    );
});

// Fetch event
self.addEventListener('fetch', function(event) {
    // Only cache GET requests
    if (event.request.method !== 'GET') return;
    
    // Skip caching for API requests
    if (event.request.url.includes('/api/')) return;
    
    event.respondWith(
        caches.match(event.request)
            .then(function(response) {
                // Return cached version or fetch from network
                if (response) {
                    return response;
                }
                return fetch(event.request);
            }
        )
    );
});

// Push event
self.addEventListener('push', function(event) {
    console.log('[SW] Push received');
    
    let notificationData = {
        title: 'Smart Study Scheduler',
        body: 'Time to review your studies!',
        icon: '/icons/icon-192.png',
        badge: '/icons/badge-72.png',
        tag: 'study-reminder',
        requireInteraction: true,
        timestamp: Date.now(),
        data: {
            url: '/dashboard.html',
            action: 'study_reminder'
        }
    };
    
    try {
        if (event.data) {
            const payload = event.data.json();
            
            // Override with payload data
            notificationData = {
                ...notificationData,
                ...payload,
                data: {
                    ...notificationData.data,
                    ...payload.data
                }
            };
        }
    } catch (e) {
        console.log('[SW] Failed to parse push payload:', e);
        // Use default notification data
    }
    
    // Add action buttons
    notificationData.actions = [
        {
            action: 'study_now',
            title: 'Study Now',
            icon: '/icons/study-icon.png'
        },
        {
            action: 'snooze',
            title: 'Remind Later',
            icon: '/icons/snooze-icon.png'
        }
    ];
    
    event.waitUntil(
        self.registration.showNotification(notificationData.title, notificationData)
            .then(() => {
                console.log('[SW] Notification shown successfully');
            })
            .catch(error => {
                console.error('[SW] Error showing notification:', error);
            })
    );
});

// Notification click event
self.addEventListener('notificationclick', function(event) {
    console.log('[SW] Notification clicked:', event);
    
    event.notification.close();
    
    const action = event.action;
    const notificationData = event.notification.data;
    
    if (action === 'study_now') {
        // Open dashboard
        event.waitUntil(
            clients.matchAll({ type: 'window' }).then(function(clientList) {
                // Check if dashboard is already open
                for (const client of clientList) {
                    if (client.url.includes('/dashboard.html') && 'focus' in client) {
                        return client.focus();
                    }
                }
                
                // Open new window/tab
                if (clients.openWindow) {
                    return clients.openWindow('/dashboard.html');
                }
            })
        );
    } else if (action === 'snooze') {
        // Schedule another notification in 30 minutes
        console.log('[SW] Snoozing notification for 30 minutes');
        
        // For demo purposes, we'll show a confirmation
        event.waitUntil(
            self.registration.showNotification('Reminder Snoozed', {
                body: 'We\'ll remind you again in 30 minutes',
                icon: '/icons/icon-192.png',
                tag: 'snooze-confirmation',
                requireInteraction: false,
                timestamp: Date.now()
            })
        );
        
        // In a real implementation, you'd communicate with the backend
        // to schedule the next reminder
        
    } else {
        // Default action - open the app
        event.waitUntil(
            clients.matchAll({ type: 'window' }).then(function(clientList) {
                const targetUrl = notificationData?.url || '/dashboard.html';
                
                // Check if the target page is already open
                for (const client of clientList) {
                    if (client.url.includes(targetUrl) && 'focus' in client) {
                        return client.focus();
                    }
                }
                
                // Check if any app page is open
                for (const client of clientList) {
                    if ((client.url.includes('/dashboard.html') || client.url === new URL('/', self.location).href) && 'focus' in client) {
                        return client.focus();
                    }
                }
                
                // Open new window/tab
                if (clients.openWindow) {
                    return clients.openWindow(targetUrl);
                }
            })
        );
    }
});

// Notification close event
self.addEventListener('notificationclose', function(event) {
    console.log('[SW] Notification closed:', event.notification.tag);
    
    // Track notification dismissals for analytics if needed
    // This could be sent to the backend for improving notification strategies
});

// Background sync (for future enhancement)
self.addEventListener('sync', function(event) {
    console.log('[SW] Background sync:', event.tag);
    
    if (event.tag === 'background-sync') {
        event.waitUntil(
            // Perform background sync operations
            doBackgroundSync()
        );
    }
});

async function doBackgroundSync() {
    try {
        // This could sync study progress, fetch new reminders, etc.
        console.log('[SW] Performing background sync...');
        
        // Example: sync pending study sessions
        // const pendingData = await getStoredPendingData();
        // await syncWithServer(pendingData);
        
    } catch (error) {
        console.error('[SW] Background sync failed:', error);
    }
}

// Message event for communication between SW and main app
self.addEventListener('message', function(event) {
    console.log('[SW] Message received:', event.data);
    
    if (event.data && event.data.type === 'SKIP_WAITING') {
        self.skipWaiting();
    }
    
    if (event.data && event.data.type === 'GET_VERSION') {
        event.ports[0].postMessage({ version: CACHE_NAME });
    }
});

console.log('[SW] Service Worker script loaded');
    


