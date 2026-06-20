/**
 * Shafmet WebApp — asosiy frontend logika.
 * SPA navigatsiya + barcha sahifalarni backend ma'lumotlari bilan to'ldirish.
 */

const App = {
    currentUser: null,
    currentTask: null, // hozir ochilgan topshiriq (camera oqimi uchun)
    cameraContext: null, // "checkin" | "checkout" | "task"

    async init() {
        if (window.Telegram && window.Telegram.WebApp) {
            window.Telegram.WebApp.ready();
            window.Telegram.WebApp.expand();
        }

        this.bindNav();
        this.bindStaticButtons();

        try {
            this.currentUser = await Api.getMe();
        } catch (err) {
            console.error("Foydalanuvchi yuklanmadi:", err);
        }

        this.fillUserPlaceholders();
        await this.loadHomeScreen();

        // Splash ekranni bir oz ko'rsatib, keyin home ga o'tamiz
        setTimeout(() => this.showScreen("screen-home"), 900);
    },

    fillUserPlaceholders() {
        const name = this.currentUser ? this.currentUser.full_name.split(" ")[0] : "Foydalanuvchi";
        const fullName = this.currentUser ? this.currentUser.full_name : "Foydalanuvchi";
        const position = this.currentUser ? this.currentUser.position : "ichki do'kon ishchisi";

        document.querySelectorAll("#home-username, #checkin-username, #task-username, #calendar-username, #profile-username, #notif-username")
            .forEach((el) => (el.textContent = name));

        const fullnameEl = document.getElementById("home-fullname");
        if (fullnameEl) fullnameEl.textContent = fullName;

        const positionEl = document.getElementById("home-position");
        if (positionEl) positionEl.textContent = position || "ichki do'kon ishchisi";

        const dateEl = document.getElementById("home-date");
        if (dateEl) dateEl.textContent = this.formatDateUz(new Date());
    },

    formatDateUz(date) {
        const days = ["yak", "dush", "sesh", "chor", "pay", "jum", "shan"];
        const months = ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentyabr", "oktyabr", "noyabr", "dekabr"];
        return `${days[date.getDay()]}-${date.getDate()}-${months[date.getMonth()]}`;
    },

    // -------------------------------------------------------------
    // NAVIGATSIYA
    // -------------------------------------------------------------
    bindNav() {
        document.querySelectorAll(".nav-item").forEach((btn) => {
            btn.addEventListener("click", () => {
                const screenId = btn.dataset.screen;
                this.showScreen(screenId);
                document.querySelectorAll(".nav-item").forEach((b) => b.classList.remove("active"));
                btn.classList.add("active");

                if (screenId === "screen-calendar") this.loadCalendarScreen();
                if (screenId === "screen-profile") this.loadProfileScreen();
                if (screenId === "screen-notifications") this.loadNotificationsScreen();
                if (screenId === "screen-home") this.loadHomeScreen();
            });
        });
    },

    showScreen(screenId) {
        document.querySelectorAll(".screen").forEach((s) => s.classList.remove("active"));
        document.getElementById(screenId).classList.add("active");

        const showNav = !["screen-camera", "screen-success-checkin", "screen-success-task", "screen-checkin", "screen-task-detail"].includes(screenId);
        document.getElementById("bottom-nav").style.display = showNav ? "flex" : "none";
    },

    bindStaticButtons() {
        // Profil kartasi bosilganda -> ishga kelish / Face ID sahifasi
        document.getElementById("btn-attendance-card").addEventListener("click", () => {
            this.showScreen("screen-checkin");
        });

        // Ishga kelish -> kamera ochish
        document.getElementById("btn-open-camera-checkin").addEventListener("click", () => {
            this.openCameraFor("checkin");
        });

        // Kamera ekranidagi "ortga"
        document.getElementById("btn-camera-back").addEventListener("click", () => {
            CameraModule.close();
            this.showScreen(this.cameraContext === "task" ? "screen-task-detail" : "screen-checkin");
        });

        // Ish boshlash (success-checkin dan home ga)
        document.getElementById("btn-start-work").addEventListener("click", () => {
            this.showScreen("screen-home");
            this.loadHomeScreen();
            document.querySelectorAll(".nav-item").forEach((b) => b.classList.remove("active"));
            document.querySelector('.nav-item[data-screen="screen-home"]').classList.add("active");
        });

        // Task detail -> kamera ochish
        document.getElementById("btn-open-camera-task").addEventListener("click", () => {
            this.openCameraFor("task");
        });

        // Success-task dan qaytish
        document.getElementById("btn-task-back-home").addEventListener("click", () => {
            this.showScreen("screen-home");
            this.loadHomeScreen();
            document.querySelectorAll(".nav-item").forEach((b) => b.classList.remove("active"));
            document.querySelector('.nav-item[data-screen="screen-home"]').classList.add("active");
        });
    },

    // -------------------------------------------------------------
    // KAMERA OQIMI (checkin / task)
    // -------------------------------------------------------------
    async openCameraFor(context) {
        this.cameraContext = context;

        const config = {
            checkin: {
                hint: "Yuzingizni doira ichiga joylashtiring va rasmga oling",
                confirmLabel: "Tasdiqlash Yuzni",
                onConfirm: (photo) => this.handleCheckInPhoto(photo),
            },
            task: {
                hint: "Bajarilgan ishni rasmga oling va yuboring",
                confirmLabel: "Jo'natish",
                onConfirm: (photo) => this.handleTaskPhoto(photo),
            },
        }[context];

        this.showScreen("screen-camera");
        await CameraModule.open({ facingMode: context === "checkin" ? "user" : "environment", ...config });
    },

    async handleCheckInPhoto(photoBase64) {
        try {
            await Api.checkIn(photoBase64);
        } catch (err) {
            console.error(err);
        }
        CameraModule.close();
        this.showScreen("screen-success-checkin");
    },

    async handleTaskPhoto(photoBase64) {
        try {
            const result = await Api.completeTask(this.currentTask.id, photoBase64);
            document.getElementById("success-task-bonus").textContent =
                `+${Math.round(result.bonus_amount).toLocaleString("ru-RU")} so'm balansingizga qo'shildi`;
        } catch (err) {
            console.error(err);
            document.getElementById("success-task-bonus").textContent = "Bonusingiz Tez Orada Beriladi";
        }
        CameraModule.close();
        this.showScreen("screen-success-task");
    },

    // -------------------------------------------------------------
    // HOME SCREEN
    // -------------------------------------------------------------
    async loadHomeScreen() {
        try {
            const attendance = await Api.getTodayAttendance();
            const statusPill = document.getElementById("home-status-text");
            if (attendance.checked_in) {
                const time = attendance.check_in_time ? new Date(attendance.check_in_time) : null;
                statusPill.textContent = time
                    ? `${String(time.getHours()).padStart(2, "0")}:${String(time.getMinutes()).padStart(2, "0")} - keldi ishga`
                    : "keldi ishga";
            } else {
                statusPill.textContent = "face id dan o'tish";
            }
        } catch (err) {
            console.error(err);
        }

        try {
            const tasks = await Api.getTodayTasks();
            this.renderTasksList(tasks);
        } catch (err) {
            console.error(err);
        }
    },

    renderTasksList(tasks) {
        const container = document.getElementById("home-tasks-list");
        container.innerHTML = "";

        if (!tasks.length) {
            container.innerHTML = `<div class="empty-state">Bugun uchun topshiriqlar yo'q 🎉</div>`;
            return;
        }

        tasks.forEach((task) => {
            const el = document.createElement("div");
            el.className = "task-item";
            el.innerHTML = `
                <div class="task-item-top">
                    <div class="task-icon"><i class="ic-${task.icon}"></i></div>
                    <div>
                        <p class="task-item-title">${task.title}</p>
                        <p class="task-item-sub">${task.subtitle || ""}</p>
                    </div>
                </div>
                <div class="task-item-footer">
                    <span class="fc-orange"><i class="ic-clock"></i> ${task.duration_hours} soatlik hisobot</span>
                    <span class="fc-blue"><i class="ic-clock"></i> tugash vaqti ${task.deadline_time}</span>
                </div>
            `;
            el.addEventListener("click", () => this.openTaskDetail(task));
            container.appendChild(el);
        });
    },

    openTaskDetail(task) {
        this.currentTask = task;
        document.getElementById("task-title").textContent = task.title;
        document.getElementById("task-subtitle").textContent = task.subtitle || "";
        document.getElementById("task-description").textContent = task.description || "";
        document.getElementById("task-bonus-amount").textContent = Math.round(task.bonus_amount).toLocaleString("ru-RU");

        const iconEl = document.querySelector("#screen-task-detail .round-icon-dark i");
        iconEl.className = `ic-${task.icon}`;

        this.showScreen("screen-task-detail");
    },

    // -------------------------------------------------------------
    // CALENDAR SCREEN
    // -------------------------------------------------------------
    async loadCalendarScreen() {
        const now = new Date();
        try {
            const data = await Api.getCalendar(now.getFullYear(), now.getMonth() + 1);
            this.renderCalendar(data);
        } catch (err) {
            console.error(err);
        }
    },

    renderCalendar(data) {
        const monthsUz = ["yanvar", "fevral", "mart", "aprel", "may", "iyun", "iyul", "avgust", "sentyabr", "oktyabr", "noyabr", "dekabr"];
        document.getElementById("calendar-month-label").textContent = monthsUz[data.month - 1];
        document.getElementById("calendar-workdays").textContent = `${data.work_days} kun`;
        document.getElementById("calendar-offdays").textContent = `${data.off_days} kun`;

        const grid = document.getElementById("calendar-grid");
        grid.innerHTML = "";
        data.days.forEach((d) => {
            const cell = document.createElement("div");
            cell.className = "cal-day" + (d.is_off ? " off" : "") + (d.is_today ? " today" : "");
            cell.textContent = d.day;
            grid.appendChild(cell);
        });
    },

    // -------------------------------------------------------------
    // PROFILE SCREEN
    // -------------------------------------------------------------
    async loadProfileScreen() {
        try {
            const me = await Api.getMe();
            document.getElementById("profile-balance").textContent = `${Math.round(me.balance).toLocaleString("ru-RU")} so'm`;
        } catch (err) {
            console.error(err);
        }

        try {
            const summary = await Api.getBalanceSummary();
            document.getElementById("profile-total-bonus").textContent = `+${Math.round(summary.total_bonus).toLocaleString("ru-RU")}`;
            document.getElementById("profile-total-penalty").textContent = `-${Math.round(summary.total_penalty).toLocaleString("ru-RU")}`;
        } catch (err) {
            console.error(err);
        }

        try {
            const transactions = await Api.getTransactions();
            this.renderTransactions(transactions);
        } catch (err) {
            console.error(err);
        }
    },

    renderTransactions(transactions) {
        const container = document.getElementById("profile-transactions-list");
        container.innerHTML = "";

        if (!transactions.length) {
            container.innerHTML = `<div class="empty-state">Hozircha tranzaksiyalar yo'q</div>`;
            return;
        }

        transactions.forEach((t) => {
            const isBonus = t.type === "bonus";
            const el = document.createElement("div");
            el.className = "transaction-item";
            const date = new Date(t.created_at);
            el.innerHTML = `
                <div>
                    <p class="transaction-reason">${t.reason}</p>
                    <p class="transaction-date">${date.toLocaleDateString("ru-RU")}</p>
                </div>
                <span class="transaction-amount ${isBonus ? "positive" : "negative"}">
                    ${isBonus ? "+" : "-"}${Math.round(t.amount).toLocaleString("ru-RU")}
                </span>
            `;
            container.appendChild(el);
        });
    },

    // -------------------------------------------------------------
    // NOTIFICATIONS SCREEN
    // -------------------------------------------------------------
    async loadNotificationsScreen() {
        try {
            const notifications = await Api.getNotifications();
            this.renderNotifications(notifications);
        } catch (err) {
            console.error(err);
        }
    },

    renderNotifications(notifications) {
        const container = document.getElementById("notif-list");
        container.innerHTML = "";

        if (!notifications.length) {
            container.innerHTML = `<div class="empty-state">Bildirishnomalar yo'q</div>`;
            return;
        }

        const icons = { bonus: "🎁", penalty: "⚠️", system: "🔔" };

        notifications.forEach((n) => {
            const el = document.createElement("div");
            el.className = "notif-item";
            const date = new Date(n.created_at);
            el.innerHTML = `
                <div class="notif-icon ${n.type}">${icons[n.type] || "🔔"}</div>
                <div>
                    <p class="notif-title">${n.title}</p>
                    <p class="notif-message">${n.message}</p>
                    <p class="notif-time">${date.toLocaleString("ru-RU")}</p>
                </div>
            `;
            container.appendChild(el);
        });
    },
};

document.addEventListener("DOMContentLoaded", () => App.init());
