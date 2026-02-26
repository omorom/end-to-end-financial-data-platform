const COLORS = {
  primary: "#3B82F6",
  green: "#10B981",
  orange: "#F59E0B",
  red: "#EF4444",
  purple: "#8B5CF6"
};

function formatMonth(d) {
  return new Date(d).toLocaleDateString("th-TH", { month: "short" });
}

// Revenue (gradient)
const ctx = document.getElementById("revenueChart").getContext("2d");
const gradient = ctx.createLinearGradient(0,0,0,300);
gradient.addColorStop(0,"rgba(59,130,246,0.3)");
gradient.addColorStop(1,"rgba(59,130,246,0)");

new Chart(ctx, {
  type: "line",
  data: {
    labels: sales.map(x => formatMonth(x[0])),
    datasets: [{
      data: sales.map(x => x[3]),
      borderColor: COLORS.primary,
      backgroundColor: gradient,
      fill: true,
      tension: 0.4
    }]
  }
});

// Category
new Chart(document.getElementById("categoryChart"), {
  type: "doughnut",
  data: {
    labels: category.map(x => x[0]),
    datasets: [{
      data: category.map(x => x[1]),
      backgroundColor: [
        COLORS.primary,
        COLORS.green,
        COLORS.orange,
        COLORS.purple
      ]
    }]
  }
});

// Top Product
new Chart(document.getElementById("topProduct"), {
  type: "bar",
  data: {
    labels: top_product.map(x => x[0]),
    datasets: [{
      data: top_product.map(x => x[1]),
      backgroundColor: COLORS.primary
    }]
  }
});

// Refund
new Chart(document.getElementById("refundChart"), {
  type: "bar",
  data: {
    labels: refund.map(x => x[0]),
    datasets: [{
      data: refund.map(x => x[1]),
      backgroundColor: COLORS.red
    }]
  }
});