// ===== Revenue by Region =====
const sorted = [...region].sort((a,b)=>b[1]-a[1]);

new Chart(document.getElementById("regionRevenue"), {
  type: "bar",
  data: {
    labels: sorted.map(x=>x[0]),
    datasets: [{
      data: sorted.map(x=>x[1]),
      backgroundColor: "#3B82F6"
    }]
  }
});

// ===== Net Revenue =====
new Chart(document.getElementById("regionNet"), {
  type: "bar",
  data: {
    labels: sorted.map(x=>x[0]),
    datasets: [{
      data: sorted.map(x=>x[2]),
      backgroundColor: "#10B981"
    }]
  }
});

// ===== Channel (stacked) =====
const channels = {};

heatmap.forEach(x=>{
  const [region, channel, value] = x;
  if(!channels[channel]) channels[channel] = {};
  channels[channel][region] = value;
});

const labels = [...new Set(heatmap.map(x=>x[0]))];

const datasets = Object.keys(channels).map(c=>({
  label: c,
  data: labels.map(r => channels[c][r] || 0)
}));

new Chart(document.getElementById("channel"), {
  type: "bar",
  data: { labels, datasets },
  options: { scales: { x: { stacked:true }, y:{ stacked:true } } }
});

// ===== Segment =====
new Chart(document.getElementById("segment"), {
  type: "doughnut",
  data: {
    labels: segment.map(x=>x[0]),
    datasets: [{
      data: segment.map(x=>x[1]),
      backgroundColor: ["#3B82F6","#F59E0B","#10B981"]
    }]
  }
});

// ===== Heatmap (ง่าย ๆ version Chart.js hack) =====
new Chart(document.getElementById("heatmap"), {
  type: "bubble",
  data: {
    datasets: heatmap.map(x=>({
      label: x[1],
      data: [{
        x: x[0],
        y: x[1],
        r: x[2] / 1000
      }]
    }))
  }
});