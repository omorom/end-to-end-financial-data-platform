const labels = sales.map(x => x[0]);

// Revenue vs Net
new Chart(document.getElementById("revNet"), {
  type: "line",
  data: {
    labels,
    datasets: [
      { label: "Revenue", data: sales.map(x=>x[1]), borderColor:"#3B82F6" },
      { label: "Net", data: sales.map(x=>x[3]), borderColor:"#10B981" }
    ]
  }
});

// Refund rate
new Chart(document.getElementById("refund"), {
  type: "line",
  data: {
    labels,
    datasets: [
      { label: "Refund", data: sales.map(x=>x[2]), borderColor:"#EF4444" }
    ]
  }
});

// Growth
new Chart(document.getElementById("growth"), {
  type: "bar",
  data: {
    labels,
    datasets: [{
      data: sales.map(x=>x[5]),
      backgroundColor: sales.map(x=> x[5]<0 ? "#EF4444" : "#10B981")
    }]
  }
});

// Combo
new Chart(document.getElementById("combo"), {
  data: {
    labels,
    datasets: [
      { type:"bar", label:"Transactions", data:sales.map(x=>x[4]) },
      { type:"line", label:"Revenue", data:sales.map(x=>x[1]) }
    ]
  }
});