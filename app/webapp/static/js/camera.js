/**
 * Camera modul.
 * MUHIM: faqat real kamera oqimi (getUserMedia) ishlatiladi, fayl tanlash/galereya YO'Q.
 * Bu Face ID va topshiriq tasdiqlash uchun bitta umumiy kamera ekranida ishlaydi.
 */
const CameraModule = (() => {
    let stream = null;
    let capturedPhotoBase64 = null;
    let onConfirmCallback = null;

    const videoEl = () => document.getElementById("camera-video");
    const canvasEl = () => document.getElementById("camera-canvas");
    const previewImg = () => document.getElementById("camera-preview-img");
    const closeBtn = () => document.getElementById("camera-close-x");
    const shootControls = () => document.getElementById("camera-shoot-controls");
    const confirmControls = () => document.getElementById("camera-confirm-controls");
    const hintEl = () => document.getElementById("camera-hint");

    async function open({ facingMode = "user", hint = "Yuzingizni doira ichiga joylashtiring", confirmLabel = "Tasdiqlash", onConfirm }) {
        onConfirmCallback = onConfirm;
        capturedPhotoBase64 = null;

        hintEl().textContent = hint;
        document.getElementById("confirm-photo-label").textContent = confirmLabel;

        resetToShootMode();

        try {
            stream = await navigator.mediaDevices.getUserMedia({
                video: { facingMode },
                audio: false,
            });
            videoEl().srcObject = stream;
            videoEl().style.display = "block";
        } catch (err) {
            alert("Kameraga ruxsat berilmadi. Iltimos brauzer sozlamalaridan kameraga ruxsat bering.");
            console.error(err);
            return false;
        }
        return true;
    }

    function resetToShootMode() {
        videoEl().style.display = "block";
        previewImg().style.display = "none";
        closeBtn().style.display = "none";
        shootControls().style.display = "block";
        confirmControls().style.display = "none";
    }

    function capture() {
        const video = videoEl();
        const canvas = canvasEl();
        const size = Math.min(video.videoWidth, video.videoHeight);

        canvas.width = 480;
        canvas.height = 480;
        const ctx = canvas.getContext("2d");

        // Markazdan kvadrat qilib kesib olamiz (doira ko'rinishiga mos)
        const sx = (video.videoWidth - size) / 2;
        const sy = (video.videoHeight - size) / 2;
        ctx.drawImage(video, sx, sy, size, size, 0, 0, 480, 480);

        capturedPhotoBase64 = canvas.toDataURL("image/jpeg", 0.85);

        previewImg().src = capturedPhotoBase64;
        previewImg().style.display = "block";
        videoEl().style.display = "none";
        closeBtn().style.display = "block";
        shootControls().style.display = "none";
        confirmControls().style.display = "block";
    }

    function retake() {
        resetToShootMode();
    }

    function confirm() {
        if (onConfirmCallback && capturedPhotoBase64) {
            onConfirmCallback(capturedPhotoBase64);
        }
    }

    function close() {
        if (stream) {
            stream.getTracks().forEach((track) => track.stop());
            stream = null;
        }
        capturedPhotoBase64 = null;
        onConfirmCallback = null;
    }

    // Tugmalarni bog'laymiz (bir marta, sahifa yuklanganda)
    document.addEventListener("DOMContentLoaded", () => {
        document.getElementById("btn-shutter").addEventListener("click", capture);
        document.getElementById("btn-camera-close").addEventListener("click", retake);
        document.getElementById("btn-confirm-photo").addEventListener("click", confirm);
    });

    return { open, close, retake };
})();
