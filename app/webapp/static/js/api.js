/**
 * API client.
 * Har bir so'rovga Telegram WebApp initData'ni header orqali yuboradi.
 */
const API_BASE = "/api";

function getInitData() {
    if (window.Telegram && window.Telegram.WebApp && window.Telegram.WebApp.initData) {
        const initData = window.Telegram.WebApp.initData;
        if (initData) return initData;
    }
    // Telegramdan tashqarida (brauzerda) test qilish uchun fallback
    return "dev_mode_bypass";
}

async function apiRequest(method, path, body = null) {
    const headers = {
        "Content-Type": "application/json",
        "X-Telegram-Init-Data": getInitData(),
    };

    const options = { method, headers };
    if (body) options.body = JSON.stringify(body);

    const response = await fetch(`${API_BASE}${path}`, options);
    if (!response.ok) {
        const errText = await response.text();
        throw new Error(`API xato (${response.status}): ${errText}`);
    }
    return response.json();
}

const Api = {
    getMe: () => apiRequest("GET", "/me"),
    getTodayAttendance: () => apiRequest("GET", "/attendance/today"),
    checkIn: (photoBase64) => apiRequest("POST", "/attendance/check-in", { photo_base64: photoBase64 }),
    checkOut: (photoBase64) => apiRequest("POST", "/attendance/check-out", { photo_base64: photoBase64 }),
    getTodayTasks: () => apiRequest("GET", "/tasks/today"),
    getTask: (taskId) => apiRequest("GET", `/tasks/${taskId}`),
    completeTask: (taskId, photoBase64) => apiRequest("POST", "/tasks/complete", { task_id: taskId, photo_base64: photoBase64 }),
    getCalendar: (year, month) => apiRequest("GET", `/calendar/${year}/${month}`),
    getBalanceSummary: () => apiRequest("GET", "/balance/summary"),
    getTransactions: () => apiRequest("GET", "/balance/transactions"),
    getNotifications: () => apiRequest("GET", "/notifications"),
};
