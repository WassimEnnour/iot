// frontend/script.js
    document.addEventListener('DOMContentLoaded', () => {
        console.log("DOM fully loaded at", new Date().toLocaleTimeString());
        const bpmEl = document.getElementById("bpm");
        const statusEl = document.getElementById("status");
        const deviceEl = document.getElementById("device");
        const lastEl = document.getElementById("last");
        const chartCanvas = document.getElementById('chart');

        console.log("DOM elements:", { bpmEl, statusEl, deviceEl, lastEl, chartCanvas });
        if (!bpmEl || !statusEl || !deviceEl || !lastEl || !chartCanvas) {
            console.error("One or more DOM elements are missing! Check index.html:", document.body.innerHTML);
            return;
        }

        const ctx = chartCanvas.getContext('2d');
        const labels = [];
        const dataPoints = [];

        const data = {
          labels: labels,
          datasets: [{
            label: 'BPM',
            data: dataPoints,
            fill: false,
            borderColor: 'rgb(75, 192, 192)',
            tension: 0.2,
            pointRadius: 3
          }]
        };

        const config = {
          type: 'line',
          data: data,
          options: {
            responsive: true,
            animation: false,
            scales: {
              x: { title: { display: true, text: 'Temps' } },
              y: { title: { display: true, text: 'BPM' }, suggestedMin: 30, suggestedMax: 140 }
            }
          }
        };

        const myChart = new Chart(ctx, config);

        console.log("Tentative de connexion au backend Socket.IO...");
        const socket = io("http://localhost:5000", {
            transports: ['websocket'],
            reconnection: true,
            reconnectionAttempts: 5, // Reduced to avoid overload
            reconnectionDelay: 2000, // 2 seconds initial delay
            reconnectionDelayMax: 10000, // 10 seconds max delay
            timeout: 20000 // 20 seconds before timing out
        });

        socket.on('connect', () => {
          console.log("✅ Connecté au backend socket:", socket.id);
        });

        socket.on('connect_error', (error) => {
          console.error('❌ Connection error:', error.message);
        });

        socket.on('disconnect', (reason) => {
          console.warn("⚠️ Socket déconnecté, raison:", reason);
        });

        socket.on('heart_rate', (payload) => {
          console.log("🟢 Événement reçu :", payload);
          if (payload.heart_rate === null || payload.heart_rate === undefined) {
            console.warn("⚠️ heart_rate vide :", payload);
            return;
          }
          const now = new Date(payload.timestamp * 1000);
          const timeLabel = now.toLocaleTimeString();
          bpmEl.textContent = `${payload.heart_rate} bpm`;
          statusEl.textContent = `État : ${payload.status}`;
          deviceEl.textContent = payload.device_id || '--';
          lastEl.textContent = timeLabel;
          console.log("DOM updates:", { bpm: bpmEl.textContent, status: statusEl.textContent, device: deviceEl.textContent, last: lastEl.textContent });
          labels.push(timeLabel);
          dataPoints.push(payload.heart_rate);
          console.log("📊 labels:", labels, "📊 dataPoints:", dataPoints);
          if (labels.length > 30) { labels.shift(); dataPoints.shift(); console.log("📉 Shifted, length:", labels.length); }
          try { myChart.update(); console.log("✅ Chart mis à jour"); } catch (err) { console.error("❌ Erreur Chart.js:", err); }
          statusEl.className = 'status';
          if (payload.status === 'high') statusEl.classList.add('alert-high');
          else if (payload.status === 'low') statusEl.classList.add('alert-low');
          else statusEl.classList.add('normal');
        });

    });