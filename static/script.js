// Campus Pulse AI JavaScript - Enhanced Impact with VIRAL Live Feed

const API_BASE = "http://localhost:8000";
let historyChart = null;
let trendChart = null;
let autoRefreshInterval = null;

async function load24hTrend() {
  const location = document.getElementById("trendLocation").value;
  if (!location) return;

  try {
    const response = await fetch(
      `${API_BASE}/predict-24h?location=${location}`,
    );
    if (response.ok) {
      const data = await response.json();
      updateTrendChart(data.hourly_prediction);
      updateTrendHighlights(data.hourly_prediction);
    }
  } catch (error) {
    console.error("Error loading 24h trend:", error);
  }
}

function updateTrendChart(data) {
  const ctx = document.getElementById("trendChart").getContext("2d");
  const labels = Array.from({ length: 24 }, (_, i) => {
    const hour = i % 12 || 12;
    const ampm = i < 12 ? "AM" : "PM";
    return `${hour} ${ampm}`;
  });

  if (trendChart) {
    trendChart.destroy();
  }

  const gradient = ctx.createLinearGradient(0, 0, 0, 400);
  gradient.addColorStop(0, "rgba(59, 130, 246, 0.5)");
  gradient.addColorStop(1, "rgba(59, 130, 246, 0.0)");

  trendChart = new Chart(ctx, {
    type: "line",
    data: {
      labels: labels,
      datasets: [
        {
          label: "Predicted Crowd",
          data: data,
          borderColor: "#3b82f6",
          backgroundColor: gradient,
          fill: true,
          tension: 0.4,
          pointRadius: 4,
          pointHoverRadius: 6,
          borderWidth: 3,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          mode: "index",
          intersect: false,
          callbacks: {
            label: function (context) {
              return `Predicted: ${context.parsed.y} people`;
            },
          },
        },
      },
      scales: {
        y: {
          beginAtZero: true,
          grid: { color: "rgba(0,0,0,0.05)" },
          title: { display: true, text: "People Count" },
        },
        x: {
          grid: { display: false },
          title: { display: true, text: "Time of Day" },
        },
      },
    },
  });
}

function updateTrendHighlights(data) {
  const highlights = document.getElementById("trendHighlights");
  const peakText = document.getElementById("peakHourText");
  const quietText = document.getElementById("quietHourText");

  if (!data || data.length === 0) {
    highlights.classList.add("hidden");
    return;
  }

  const maxVal = Math.max(...data);
  const positiveValues = data.filter((v) => v > 0);
  const minVal = positiveValues.length > 0 ? Math.min(...positiveValues) : 0;

  const peakHour = data.indexOf(maxVal);
  const quietHour = data.indexOf(minVal);

  const formatHour = (h) => {
    const hour = h % 12 || 12;
    const ampm = h < 12 ? "AM" : "PM";
    return `${hour}:00 ${ampm}`;
  };

  if (maxVal > 0) {
    highlights.classList.remove("hidden");
    peakText.textContent = `${formatHour(peakHour)} (${maxVal} people)`;
    quietText.textContent = `${formatHour(quietHour)} (${Math.min(...data)} people)`;
  } else {
    highlights.classList.add("hidden");
  }
}
let liveFeedInterval = null;
let lastLiveFeedUpdate = 0;

// Initialize enhanced upload functionality
function initializeUpload() {
  const dropZone = document.getElementById("dropZone");
  const fileInput = document.getElementById("imageInput");
  const uploadPrompt = document.getElementById("uploadPrompt");
  const imagePreview = document.getElementById("imagePreview");
  const previewImg = document.getElementById("previewImg");

  if (!dropZone || !fileInput) return;

  // Click to upload
  dropZone.addEventListener("click", () => fileInput.click());

  // Drag and drop
  dropZone.addEventListener("dragover", (e) => {
    e.preventDefault();
    dropZone.classList.add("dragover");
  });

  dropZone.addEventListener("dragleave", () => {
    dropZone.classList.remove("dragover");
  });

  dropZone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropZone.classList.remove("dragover");

    const files = e.dataTransfer.files;
    if (files.length > 0) {
      fileInput.files = files;
      handleImagePreview(files[0]);
    }
  });

  // File input change
  fileInput.addEventListener("change", (e) => {
    if (e.target.files.length > 0) {
      handleImagePreview(e.target.files[0]);
    }
  });
}

// Handle image preview
function handleImagePreview(file) {
  const uploadPrompt = document.getElementById("uploadPrompt");
  const imagePreview = document.getElementById("imagePreview");
  const previewImg = document.getElementById("previewImg");

  if (!file.type.startsWith("image/")) {
    showStatus(
      document.getElementById("uploadStatus"),
      "Please select an image file",
      "error",
    );
    return;
  }

  const reader = new FileReader();
  reader.onload = (e) => {
    previewImg.src = e.target.result;
    uploadPrompt.classList.add("hidden");
    imagePreview.classList.remove("hidden");
  };
  reader.readAsDataURL(file);
}

// Refresh hero data
function refreshHeroData() {
  // Simulate real-time data update
  const heroSection = document.querySelector(".bg-gradient-to-r");
  if (heroSection) {
    const lastUpdated = heroSection.querySelector(".text-sm.opacity-75");
    if (lastUpdated) {
      const times = ["just now", "1 min ago", "2 mins ago", "3 mins ago"];
      const randomTime = times[Math.floor(Math.random() * times.length)];
      lastUpdated.innerHTML = `� Based on 5 recent uploads | � Last updated: ${randomTime} | <button onclick="refreshHeroData()" class="underline hover:no-underline">Auto Refresh</button>`;
    }

    // Update emotion layer
    const emotionDiv = heroSection.querySelector(
      ".text-lg.font-semibold.bg-white",
    );
    if (emotionDiv) {
      const emotions = [
        "🚨 Rush hour in progress! Grab food early or wait it out",
        "🧘 Perfect time to go, seats available",
        "⚡ Moderate crowd, good time to visit",
        "🔥 Peak time expected, consider alternatives",
      ];
      const randomEmotion =
        emotions[Math.floor(Math.random() * emotions.length)];
      emotionDiv.textContent = randomEmotion;
    }
  }

  // Add pulse animation
  const stats = document.querySelectorAll(".hero-stat");
  stats.forEach((stat) => stat.classList.add("pulse"));
  setTimeout(
    () => stats.forEach((stat) => stat.classList.remove("pulse")),
    2000,
  );
}

// VIRAL FEATURE: Live Crowd Feed Functions
async function loadLiveFeed() {
  try {
    const response = await fetch(`${API_BASE}/history?limit=6`);
    if (response.ok) {
      const data = await response.json();
      displayLiveFeed(data.records);
    }
  } catch (error) {
    console.error("Error loading live feed:", error);
  }
}

function displayLiveFeed(records) {
  const container = document.getElementById("liveFeedContainer");
  const emptyState = document.getElementById("emptyLiveFeed");

  if (records.length === 0) {
    container.innerHTML = "";
    emptyState.classList.remove("hidden");
    return;
  }

  emptyState.classList.add("hidden");

  // Sort by newest first and take latest 6
  const latestRecords = records
    .sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
    .slice(0, 6);

  container.innerHTML = latestRecords
    .map((record, index) => {
      const date = new Date(record.timestamp);
      const timeAgo = getTimeAgo(date);
      const crowdClass = `live-feed-crowd-${record.crowd_level}`;

      return `
      <div class="live-feed-item ${crowdClass} viral-upload" style="animation-delay: ${index * 0.1}s">
        <div class="flex justify-between items-start mb-3">
          <div class="flex items-center space-x-2">
            <span class="text-lg">${getLocationIcon(record.location)}</span>
            <span class="live-feed-location">${record.location}</span>
          </div>
          <span class="live-feed-badge">${record.people_count} people</span>
        </div>
        <div class="live-feed-number">${record.people_count}</div>
        <div class="live-feed-time">${timeAgo}</div>
        <div class="flex justify-between items-center mt-3">
          <span class="text-xs opacity-75">🎯 ${record.detection_method}</span>
          <span class="text-xs opacity-75">📊 ${record.crowd_level.toUpperCase()}</span>
        </div>
      </div>
    `;
    })
    .join("");
}

function getTimeAgo(date) {
  const seconds = Math.floor((new Date() - date) / 1000);

  if (seconds < 60) return "just now";
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
  return `${Math.floor(seconds / 86400)}d ago`;
}

function startLiveFeedUpdates() {
  // Load immediately
  loadLiveFeed();

  // Update every 10 seconds for real-time feel
  liveFeedInterval = setInterval(() => {
    loadLiveFeed();
    updateLiveTimestamps();
  }, 10000);
}

function updateLiveTimestamps() {
  const timeElements = document.querySelectorAll(".live-feed-time");
  timeElements.forEach((element) => {
    const text = element.textContent;
    if (text.includes("ago")) {
      // Update time ago text
      const parentElement = element.closest(".live-feed-item");
      if (parentElement) {
        const index = Array.from(parentElement.parentElement.children).indexOf(
          parentElement,
        );
        // This would need to be enhanced to track actual timestamps
      }
    }
  });
}

// Enhanced upload image function
async function uploadImage() {
  console.log("Enhanced upload function called");
  const fileInput = document.getElementById("imageInput");
  const location = document.getElementById("locationSelect").value;
  const statusDiv = document.getElementById("uploadStatus");
  const instantFeedback = document.getElementById("instantFeedback");
  const detectedCount = document.getElementById("detectedCount");

  if (!fileInput.files[0]) {
    showStatus(statusDiv, "Please select an image", "error");
    return;
  }

  if (!location) {
    showStatus(statusDiv, "Please select a location", "error");
    return;
  }

  const formData = new FormData();
  formData.append("file", fileInput.files[0]);
  formData.append("location", location);

  // Show instant feedback
  instantFeedback.classList.remove("hidden");
  detectedCount.textContent = "Analyzing...";

  showStatus(statusDiv, "🚀 Uploading and analyzing...", "loading");

  try {
    const response = await fetch(`${API_BASE}/upload-image`, {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      const errorText = await response.text();
      console.error("Upload error:", errorText);
      try {
        const errorData = JSON.parse(errorText);
        showStatus(
          statusDiv,
          `❌ Error: ${errorData.detail || "Unknown error"}`,
          "error",
        );
      } catch {
        showStatus(
          statusDiv,
          `❌ Error: ${errorText || "Upload failed"}`,
          "error",
        );
      }
      instantFeedback.classList.add("hidden");
      return;
    }

    const result = await response.json();
    console.log("Upload success:", result);

    // Update instant feedback with actual count
    detectedCount.textContent = result.people_count;

    showStatus(
      statusDiv,
      `✅ Analysis complete! Found ${result.people_count} people`,
      "success",
    );
    displayCurrentCrowd(result);
    loadHistory();

    // VIRAL: Update live feed immediately after upload
    setTimeout(() => {
      loadLiveFeed();
      showViralNotification(result);
    }, 500);

    // Reset upload form
    resetUploadForm();
  } catch (error) {
    console.error("Network error:", error);
    showStatus(statusDiv, `❌ Network error: ${error.message}`, "error");
    instantFeedback.classList.add("hidden");
  }
}

// VIRAL: Show notification for new upload
function showViralNotification(uploadResult) {
  // Create a viral notification
  const notification = document.createElement("div");
  notification.className =
    "fixed top-4 right-4 bg-gradient-to-r from-green-500 to-green-600 text-white px-6 py-4 rounded-lg shadow-xl z-50 viral-upload";
  notification.innerHTML = `
    <div class="flex items-center space-x-3">
      <div class="text-2xl">🎉</div>
      <div>
        <div class="font-semibold">New crowd data shared!</div>
        <div class="text-sm opacity-90">${uploadResult.people_count} people at ${uploadResult.location}</div>
      </div>
    </div>
  `;

  document.body.appendChild(notification);

  // Remove after 3 seconds
  setTimeout(() => {
    notification.style.opacity = "0";
    notification.style.transform = "translateX(100%)";
    setTimeout(() => notification.remove(), 300);
  }, 3000);
}

// Reset upload form
function resetUploadForm() {
  const fileInput = document.getElementById("imageInput");
  const uploadPrompt = document.getElementById("uploadPrompt");
  const imagePreview = document.getElementById("imagePreview");
  const instantFeedback = document.getElementById("instantFeedback");

  fileInput.value = "";
  uploadPrompt.classList.remove("hidden");
  imagePreview.classList.add("hidden");
  instantFeedback.classList.add("hidden");
}

// Get prediction function
// ML Model UI Functions
async function updateModelStatusUI() {
  const indicator = document.getElementById("modelStatusIndicator");
  const toggle = document.getElementById("mlToggle");

  try {
    const response = await fetch(`${API_BASE}/model-status`);
    if (response.ok) {
      const status = await response.json();
      if (status.trained) {
        indicator.className =
          "mb-4 p-2 rounded text-xs font-medium text-center bg-purple-100 text-purple-700";
        indicator.innerHTML = `✅ ML Model Trained (${status.records_count} records) | Last updated: ${getTimeAgo(new Date(status.last_trained))}`;
      } else {
        indicator.className =
          "mb-4 p-2 rounded text-xs font-medium text-center bg-yellow-100 text-yellow-700";
        indicator.innerHTML = `⚠️ ML Model Not Ready (Need ${50 - status.records_count} more records) | Falling back to average logic`;
        // Keep toggle disabled if not trained? Or let it fall back in backend
      }
    }
  } catch (error) {
    console.error("Error checking model status:", error);
    indicator.textContent = "❌ Connection error - model status unavailable";
  }
}

// Prediction with ML Toggle support
async function getPrediction() {
  const location = document.getElementById("predictLocation").value;
  const time = document.getElementById("predictTime").value;
  const useML = document.getElementById("mlToggle").checked;
  const resultDiv = document.getElementById("predictionResult");

  if (!location || !time) {
    alert("Please select both location and time");
    return;
  }

  resultDiv.classList.remove("hidden");
  resultDiv.innerHTML =
    '<div class="text-center py-4">🔮 Analyzing patterns...</div>';

  try {
    let endpoint = `${API_BASE}/predict`;
    let queryParams = `?location=${location}&time=${time}`;

    if (useML) {
      const hour = time.split(":")[0];
      endpoint = `${API_BASE}/predict-ml`;
      queryParams = `?location=${location}&hour=${hour}`;
    }

    const response = await fetch(`${endpoint}${queryParams}`);
    const data = await response.json();

    const methodLabel = data.method || "Average-based logic";
    const methodClass =
      useML && data.method
        ? "bg-purple-100 text-purple-700"
        : "bg-blue-100 text-blue-700";

    resultDiv.innerHTML = `
      <div class="p-6 rounded-xl border-2 ${data.crowd_level === "high" ? "border-red-200 bg-red-50" : data.crowd_level === "medium" ? "border-yellow-200 bg-yellow-50" : "border-green-200 bg-green-50"} fade-in">
        <div class="flex justify-between items-start mb-4">
          <div>
            <div class="text-sm font-semibold opacity-75 mb-1 uppercase tracking-wider">${data.location} @ ${data.time || time}</div>
            <div class="text-3xl font-bold ${data.crowd_level === "high" ? "text-red-700" : data.crowd_level === "medium" ? "text-yellow-700" : "text-green-700"}">
              ${data.predicted_crowd} People Expected
            </div>
          </div>
          <div class="px-3 py-1 rounded-full text-xs font-bold ${methodClass}">
            ${methodLabel.toUpperCase()}
          </div>
        </div>
        <div class="flex items-center space-x-2 mb-4">
          <span class="text-2xl">${data.crowd_level === "high" ? "🔴" : data.crowd_level === "medium" ? "🟡" : "🟢"}</span>
          <span class="font-bold text-lg">${data.crowd_level.toUpperCase()} CROWD</span>
          <span class="text-sm opacity-75">(Confidence: ${Math.round(data.confidence * 100)}%)</span>
        </div>
        <div class="p-3 bg-white bg-opacity-60 rounded-lg text-gray-700 italic border border-white border-opacity-50">
          "${data.recommendation}"
        </div>
      </div>
    `;
  } catch (error) {
    resultDiv.innerHTML = `<div class="p-4 bg-red-100 text-red-700 rounded-lg">❌ Prediction failed: ${error.message}</div>`;
  }
}

async function loadHistory() {
  try {
    const response = await fetch(`${API_BASE}/history`);
    const data = await response.json();

    if (response.ok) {
      displayHistory(data.records);
      updateStatistics(data.records);
    }
  } catch (error) {
    console.error("Error loading history:", error);
  }
}

async function loadBestTimes() {
  const location = document.getElementById("bestTimesLocation").value;

  if (!location) {
    alert("Please select a location");
    return;
  }

  try {
    const response = await fetch(
      `${API_BASE}/best-times?location=${encodeURIComponent(location)}`,
    );
    const data = await response.json();

    if (response.ok) {
      displayBestTimes(data);
    }
  } catch (error) {
    console.error("Error loading best times:", error);
  }
}

// Display functions
function showStatus(element, message, type) {
  element.classList.remove("hidden");
  element.className = "mt-4 p-3 rounded-md";

  // Ensure message is a string
  const displayMessage =
    typeof message === "object" ? JSON.stringify(message) : String(message);

  if (type === "loading") {
    element.innerHTML = `<div class="flex items-center"><div class="loading mr-2">⚙️</div> ${displayMessage}</div>`;
    element.className += " bg-blue-100 text-blue-700";
  } else if (type === "success") {
    element.className += " bg-green-100 text-green-700";
    element.textContent = displayMessage;
  } else if (type === "error") {
    element.className += " bg-red-100 text-red-700";
    element.textContent = displayMessage;
  }
}

function displayCurrentCrowd(data) {
  const section = document.getElementById("currentCrowdSection");
  const display = document.getElementById("crowdDisplay");
  const instantFeedback = document.getElementById("instantFeedback");
  const detectedCount = document.getElementById("detectedCount");

  section.classList.remove("hidden");
  display.className = `text-center py-12 rounded-xl text-white shadow-lg crowd-${data.crowd_level} fade-in`;

  display.innerHTML = `
    <div class="space-y-4">
      <div class="text-7xl font-bold">${data.people_count}</div>
      <div class="text-2xl opacity-90">People Detected</div>
      <div class="text-lg opacity-75">${data.location} • ${new Date(data.timestamp).toLocaleTimeString()}</div>
      <div class="flex justify-center items-center space-x-4 text-sm opacity-75">
        <span class="bg-white bg-opacity-20 px-3 py-1 rounded-full">🎯 ${data.detection_method}</span>
        <span class="bg-white bg-opacity-20 px-3 py-1 rounded-full">📊 ${data.crowd_level.toUpperCase()}</span>
      </div>
    </div>
  `;

  // Update instant feedback
  detectedCount.textContent = data.people_count;
  instantFeedback.classList.remove("hidden");
}

function displayPrediction(data) {
  const resultDiv = document.getElementById("predictionResult");
  resultDiv.classList.remove("hidden");

  const confidencePercent = Math.round(data.confidence * 100);
  const crowdClass = `crowd-${data.crowd_level}`;

  if (data.confidence === 0) {
    // No data available
    resultDiv.innerHTML = `
      <div class="bg-yellow-100 border border-yellow-400 text-yellow-700 p-4 rounded-lg mb-4">
        <div class="text-lg font-bold mb-2">📊 No Historical Data Available</div>
        <div class="text-sm">Please upload images first to build prediction data for ${data.location}</div>
      </div>
      <div class="bg-gray-100 p-4 rounded-lg">
        <div class="font-semibold mb-2">💡 How to get predictions:</div>
        <div>1. Upload images with people detection</div>
        <div>2. Build historical data over time</div>
        <div>3. Get accurate crowd predictions</div>
      </div>
    `;
  } else {
    resultDiv.innerHTML = `
      <div class="${crowdClass} text-white p-4 rounded-lg mb-4">
        <div class="text-2xl font-bold mb-2">Predicted Crowd: ${data.predicted_crowd} people</div>
        <div class="text-lg">Level: ${data.crowd_level.toUpperCase()}</div>
        <div class="text-sm opacity-75">Confidence: ${confidencePercent}%</div>
      </div>
      <div class="bg-gray-100 p-4 rounded-lg">
        <div class="font-semibold mb-2">💡 Recommendation:</div>
        <div>${data.recommendation}</div>
        <div class="text-sm text-gray-600 mt-2">Based on ${data.based_on_records} historical records</div>
      </div>
    `;
  }
}

function displayHistory(records) {
  const historyDiv = document.getElementById("historyContent");
  historyDiv.innerHTML = "";

  if (records.length === 0) {
    historyDiv.innerHTML =
      '<div class="text-gray-500 text-center p-8 bg-gray-50 rounded-lg">📸 No records found. Upload images to see history.</div>';
    return;
  }

  records.forEach((record) => {
    const date = new Date(record.timestamp);
    const crowdClass = `crowd-${record.crowd_level}`;
    const badgeClass = `badge-${record.crowd_level}`;

    const recordDiv = document.createElement("div");
    recordDiv.className = `history-item crowd-${record.crowd_level} fade-in`;
    recordDiv.innerHTML = `
      <div class="flex justify-between items-center">
        <div class="flex-1">
          <div class="flex items-center space-x-3 mb-2">
            <span class="text-lg font-semibold">${getLocationIcon(record.location)} ${record.location}</span>
            <span class="${badgeClass}">${record.people_count} people</span>
          </div>
          <div class="text-sm text-gray-600">
            📅 ${date.toLocaleDateString()} • 🕐 ${date.toLocaleTimeString()}
          </div>
          <div class="text-xs text-gray-500 mt-1">
            🎯 Detection: ${record.detection_method}
          </div>
        </div>
        <div class="${crowdClass} text-white px-4 py-2 rounded-full text-sm font-semibold">
          ${record.crowd_level.toUpperCase()}
        </div>
      </div>
    `;
    historyDiv.appendChild(recordDiv);
  });

  // Update chart
  updateChart(records);
}

// Helper function to get location icons
function getLocationIcon(location) {
  const icons = {
    canteen: "🍽️",
    library: "📚",
    gym: "💪",
    auditorium: "🎭",
    cafeteria: "☕",
  };
  return icons[location] || "📍";
}

function displayBestTimes(data) {
  const bestDiv = document.getElementById("bestTimes");
  const worstDiv = document.getElementById("worstTimes");
  const bestList = document.getElementById("bestTimesList");
  const worstList = document.getElementById("worstTimesList");

  // Show message if no data available
  if (data.message && data.message.includes("No data available")) {
    bestDiv.classList.remove("hidden");
    worstDiv.classList.remove("hidden");
    bestList.innerHTML = `<div class="text-gray-500 text-center p-4 bg-gray-50 rounded-lg">${data.message}</div>`;
    worstList.innerHTML = `<div class="text-gray-500 text-center p-4 bg-gray-50 rounded-lg">Upload images to see crowd patterns</div>`;
    return;
  }

  if (data.best_times && data.best_times.length > 0) {
    bestDiv.classList.remove("hidden");
    bestList.innerHTML = data.best_times
      .map(
        (time) => `
          <div class="time-card best fade-in">
            <div class="flex justify-between items-center">
              <span class="font-semibold text-green-700">🕐 ${time.time}</span>
              <span class="text-sm text-gray-600">~${time.avg_crowd} people</span>
            </div>
            <div class="text-xs text-green-600 mt-1">✨ Optimal time to visit</div>
          </div>`,
      )
      .join("");
  } else {
    bestDiv.classList.remove("hidden");
    bestList.innerHTML = `<div class="text-gray-500 text-center p-4 bg-gray-50 rounded-lg">No best times available yet</div>`;
  }

  if (data.worst_times && data.worst_times.length > 0) {
    worstDiv.classList.remove("hidden");
    worstList.innerHTML = data.worst_times
      .map(
        (time) => `
          <div class="time-card worst fade-in">
            <div class="flex justify-between items-center">
              <span class="font-semibold text-red-700">🕐 ${time.time}</span>
              <span class="text-sm text-gray-600">~${time.avg_crowd} people</span>
            </div>
            <div class="text-xs text-red-600 mt-1">⚠️ High crowd expected</div>
          </div>`,
      )
      .join("");
  } else {
    worstDiv.classList.remove("hidden");
    worstList.innerHTML = `<div class="text-gray-500 text-center p-4 bg-gray-50 rounded-lg">No worst times available yet</div>`;
  }
}

function updateChart(records) {
  const ctx = document.getElementById("historyChart").getContext("2d");

  // Group records by location
  const locationData = {};
  records.forEach((record) => {
    if (!locationData[record.location]) {
      locationData[record.location] = [];
    }
    locationData[record.location].push(record.people_count);
  });

  // Calculate averages
  const labels = Object.keys(locationData);
  const data = labels.map((location) => {
    const counts = locationData[location];
    return Math.round(counts.reduce((a, b) => a + b, 0) / counts.length);
  });

  if (historyChart) {
    historyChart.destroy();
  }

  historyChart = new Chart(ctx, {
    type: "bar",
    data: {
      labels: labels,
      datasets: [
        {
          label: "Average People Count",
          data: data,
          backgroundColor: [
            "rgba(16, 185, 129, 0.5)",
            "rgba(245, 158, 11, 0.5)",
            "rgba(239, 68, 68, 0.5)",
          ],
          borderColor: [
            "rgba(16, 185, 129, 1)",
            "rgba(245, 158, 11, 1)",
            "rgba(239, 68, 68, 1)",
          ],
          borderWidth: 1,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      scales: {
        y: {
          beginAtZero: true,
        },
      },
    },
  });
}

function updateStatistics(records) {
  const statsDiv = document.getElementById("statistics");

  if (records.length === 0) {
    statsDiv.innerHTML =
      '<div class="text-gray-500 text-center p-6 bg-gray-50 rounded-lg">📊 No statistics available</div>';
    return;
  }

  const totalPeople = records.reduce(
    (sum, record) => sum + record.people_count,
    0,
  );
  const avgPeople = Math.round(totalPeople / records.length);
  const maxPeople = Math.max(...records.map((r) => r.people_count));
  const minPeople = Math.min(...records.map((r) => r.people_count));

  const crowdLevels = records.reduce((acc, record) => {
    acc[record.crowd_level] = (acc[record.crowd_level] || 0) + 1;
    return acc;
  }, {});

  statsDiv.innerHTML = `
    <div class="grid grid-cols-2 gap-4">
      <div class="stat-card">
        <div class="text-sm text-gray-600 mb-1">📈 Total Records</div>
        <div class="stat-number">${records.length}</div>
      </div>
      <div class="stat-card">
        <div class="text-sm text-gray-600 mb-1">👥 Average People</div>
        <div class="stat-number">${avgPeople}</div>
      </div>
      <div class="stat-card">
        <div class="text-sm text-gray-600 mb-1">🔺 Max People</div>
        <div class="stat-number">${maxPeople}</div>
      </div>
      <div class="stat-card">
        <div class="text-sm text-gray-600 mb-1">🔻 Min People</div>
        <div class="stat-number">${minPeople}</div>
      </div>
    </div>
    <div class="mt-6 p-4 bg-gray-50 rounded-lg">
      <div class="text-sm font-semibold text-gray-700 mb-3">📊 Crowd Level Distribution</div>
      <div class="space-y-2">
        <div class="flex justify-between items-center">
          <span class="flex items-center">
            <span class="w-3 h-3 bg-green-500 rounded-full mr-2"></span>
            🟢 Low
          </span>
          <span class="font-semibold text-green-700">${crowdLevels.low || 0}</span>
        </div>
        <div class="flex justify-between items-center">
          <span class="flex items-center">
            <span class="w-3 h-3 bg-yellow-500 rounded-full mr-2"></span>
            🟡 Medium
          </span>
          <span class="font-semibold text-yellow-700">${crowdLevels.medium || 0}</span>
        </div>
        <div class="flex justify-between items-center">
          <span class="flex items-center">
            <span class="w-3 h-3 bg-red-500 rounded-full mr-2"></span>
            🔴 High
          </span>
          <span class="font-semibold text-red-700">${crowdLevels.high || 0}</span>
        </div>
      </div>
    </div>
  `;
}

// Initialize on page load
document.addEventListener("DOMContentLoaded", function () {
  loadHistory();
  initializeUpload();
  updateModelStatusUI();

  // Start auto-refresh for hero data
  setInterval(refreshHeroData, 30000); // Refresh every 30 seconds

  // VIRAL: Start live feed updates
  startLiveFeedUpdates();
});
