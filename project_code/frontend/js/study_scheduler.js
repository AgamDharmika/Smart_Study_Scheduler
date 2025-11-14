const API_URL = "http://127.0.0.1:5000/api";
let reminders = {}; // store reminders per topic

// === Request notification permission ===
if (Notification.permission !== "granted") {
  Notification.requestPermission();
}

// === Schedule per-topic reminders ===
function scheduleReminder(topicId, topicName, reminderTime) {
  const now = new Date();
  const target = new Date(reminderTime);
  const delay = target - now;
  if (delay <= 0) return;

  const timer = setTimeout(() => {
    showInteractiveNotification(topicId, topicName);
  }, delay);

  reminders[topicId] = timer;
}

// === Snooze ===
function snoozeReminder(topicId, minutes = 10) {
  clearTimeout(reminders[topicId]);
  const snoozeTime = new Date(Date.now() + minutes * 60000);
  scheduleReminder(topicId, "Snoozed Topic", snoozeTime);
  alert(`🔕 Snoozed for ${minutes} minutes`);
}

// === Interactive Web Notification ===
function showInteractiveNotification(topicId, topicName) {
  if (Notification.permission !== "granted") return;

  const notification = new Notification("📚 Time to Revise!", {
    body: `Topic: ${topicName}\nClick to mark as done or snooze.`,
    requireInteraction: true,
    actions: [
      { action: "done", title: "✅ Mark Done" },
      { action: "snooze", title: "😴 Snooze 10 min" }
    ]
  });

  notification.onclick = () => markDone(topicId);
  notification.onclose = () => console.log("Notification closed");

  // Handle actions
  notification.addEventListener("notificationclick", (event) => {
    if (event.action === "done") markDone(topicId);
    else if (event.action === "snooze") snoozeReminder(topicId, 10);
  });
}

// === Mark revision done ===
async function markDone(topicId) {
  const difficulty = parseFloat(prompt("Enter topic difficulty (0–1):"));
  const study_hours = parseFloat(prompt("Hours studied:"));

  const res = await fetch(`${API_URL}/mark_revised`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ topic_id: topicId, study_hours, difficulty })
  });

  const data = await res.json();
  alert(`✅ ${data.message}`);
}
