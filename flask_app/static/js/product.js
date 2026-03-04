// ===== TOP 10 =====
const sorted = [...product].sort((a,b)=>b[3]-a[3]).slice(0,10);

new Chart(document.getElementById("topProducts"), {
  type: "bar",
  data: {
    labels: sorted.map(x=>x[0]),
    datasets: [{
      data: sorted.map(x=>x[3]),
      backgroundColor: "#3B82F6"
    }]
  }
});

// ===== REFUND RATE =====
const refundSorted = [...product].sort((a,b)=>b[4]-a[4]).slice(0,10);

new Chart(document.getElementById("refundProducts"), {
  type: "bar",
  data: {
    labels: refundSorted.map(x=>x[0]),
    datasets: [{
      data: refundSorted.map(x=>x[4]),
      backgroundColor: "#EF4444"
    }]
  },
  options: {
    indexAxis: 'y'
  }
});

// ===== SCATTER MATRIX =====
new Chart(document.getElementById("scatter"), {
  type: "bubble",
  data: {
    datasets: product.map(p => ({
      label: p[0],
      data: [{
        x: p[2], // transactions
        y: p[3], // net revenue
        r: p[4] * 20 // refund rate size
      }],
      backgroundColor: getColor(p[1])
    }))
  }
});

// ===== COLOR BY CATEGORY =====
function getColor(cat) {
  const colors = {
    "A": "#3B82F6",
    "B": "#10B981",
    "C": "#F59E0B"
  };
  return colors[cat] || "#8B5CF6";
}