const state = {
  newOrder: null,
  lastResult: null,
};

const form = document.querySelector("#optimizer-form");
const loading = document.querySelector("#loading");
const summaryGrid = document.querySelector("#summary-grid");
const clusterList = document.querySelector("#cluster-list");
const routeMap = document.querySelector("#route-map");
const chart = document.querySelector("#convergence-chart");
const dynamicStatus = document.querySelector("#dynamic-status");

function valueOf(id) {
  return Number(document.querySelector(`#${id}`).value);
}

function payload() {
  const data = {
    customers: valueOf("customers"),
    vehicles: valueOf("vehicles"),
    capacity: valueOf("capacity"),
    iterations: valueOf("iterations"),
    ants: valueOf("ants"),
    seed: valueOf("seed"),
  };

  if (state.newOrder) {
    data.newOrder = state.newOrder;
  }

  return data;
}

async function optimize() {
  loading.classList.add("active");
  try {
    const response = await fetch("/api/optimize", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload()),
    });

    if (!response.ok) {
      throw new Error("Optimization request failed");
    }

    const result = await response.json();
    state.lastResult = result;
    render(result);
  } catch (error) {
    dynamicStatus.textContent = error.message;
  } finally {
    loading.classList.remove("active");
  }
}

function render(result) {
  renderSummary(result.summary);
  renderMap(result);
  renderClusters(result.clusters);
  renderChart(result.clusters);

  if (result.dynamic) {
    dynamicStatus.textContent = `New order assigned to cluster ${result.dynamic.assignedCluster + 1}.`;
  } else if (!state.newOrder) {
    dynamicStatus.textContent = "No dynamic order added.";
  }
}

function renderSummary(summary) {
  const metrics = [
    ["Customers", summary.totalCustomers],
    ["Vehicles Used", summary.totalVehiclesUsed],
    ["Fleet Distance", summary.totalDistance],
    ["Fleet Cost", summary.totalCost],
    ["Late Deliveries", summary.lateDeliveries],
  ];

  summaryGrid.innerHTML = metrics
    .map(([label, value]) => `<div class="metric"><span>${label}</span><strong>${value}</strong></div>`)
    .join("");
}

function svgPoint(point) {
  return `${point.x},${100 - point.y}`;
}

function renderMap(result) {
  routeMap.innerHTML = "";

  const gridFrame = document.createElementNS("http://www.w3.org/2000/svg", "rect");
  gridFrame.setAttribute("x", "0");
  gridFrame.setAttribute("y", "0");
  gridFrame.setAttribute("width", "100");
  gridFrame.setAttribute("height", "100");
  gridFrame.setAttribute("fill", "transparent");
  routeMap.appendChild(gridFrame);

  result.clusters.forEach((cluster) => {
    cluster.segments.forEach((segment) => {
      const route = document.createElementNS("http://www.w3.org/2000/svg", "polyline");
      route.setAttribute("points", segment.map(svgPoint).join(" "));
      route.setAttribute("fill", "none");
      route.setAttribute("stroke", cluster.color);
      route.setAttribute("stroke-width", "0.75");
      route.setAttribute("stroke-linecap", "round");
      route.setAttribute("stroke-linejoin", "round");
      route.setAttribute("opacity", "0.82");
      routeMap.appendChild(route);
    });
  });

  result.customers.forEach((customer) => {
    const circle = document.createElementNS("http://www.w3.org/2000/svg", "circle");
    const cluster = result.clusters.find((item) => item.id === customer.cluster);
    circle.setAttribute("cx", customer.x);
    circle.setAttribute("cy", 100 - customer.y);
    circle.setAttribute("r", state.newOrder && customer.id === result.summary.totalCustomers ? "1.65" : "1.15");
    circle.setAttribute("fill", cluster ? cluster.color : "#64748b");
    circle.setAttribute("class", "customer-dot");
    circle.setAttribute("opacity", "0.92");
    circle.innerHTML = `<title>Customer ${customer.id}: demand ${customer.demand}, window ${customer.timeStart}-${customer.timeEnd}</title>`;
    routeMap.appendChild(circle);
  });

  const warehouse = document.createElementNS("http://www.w3.org/2000/svg", "rect");
  warehouse.setAttribute("x", result.warehouse.x - 2);
  warehouse.setAttribute("y", 100 - result.warehouse.y - 2);
  warehouse.setAttribute("width", "4");
  warehouse.setAttribute("height", "4");
  warehouse.setAttribute("rx", "0.6");
  warehouse.setAttribute("fill", "#111827");
  warehouse.innerHTML = "<title>Warehouse</title>";
  routeMap.appendChild(warehouse);
}

function renderClusters(clusters) {
  clusterList.innerHTML = clusters
    .map(
      (cluster) => `
        <div class="cluster-card" style="border-left-color: ${cluster.color}">
          <h3>Cluster ${cluster.id + 1}</h3>
          <div class="cluster-stats">
            <div><span>Customers</span><strong>${cluster.customerCount}</strong></div>
            <div><span>Vehicles</span><strong>${cluster.vehiclesUsed}</strong></div>
            <div><span>Late</span><strong>${cluster.timeSummary.late}</strong></div>
            <div><span>Distance</span><strong>${cluster.distance}</strong></div>
            <div><span>Cost</span><strong>${cluster.cost}</strong></div>
            <div><span>Route Nodes</span><strong>${cluster.route.length}</strong></div>
          </div>
        </div>
      `,
    )
    .join("");
}

function renderChart(clusters) {
  const ctx = chart.getContext("2d");
  const width = chart.width;
  const height = chart.height;
  ctx.clearRect(0, 0, width, height);
  ctx.fillStyle = "#fbfdff";
  ctx.fillRect(0, 0, width, height);
  ctx.strokeStyle = "#d9e0e6";
  ctx.lineWidth = 1;

  for (let i = 0; i <= 4; i += 1) {
    const y = 20 + (i * (height - 40)) / 4;
    ctx.beginPath();
    ctx.moveTo(36, y);
    ctx.lineTo(width - 16, y);
    ctx.stroke();
  }

  const allValues = clusters.flatMap((cluster) => cluster.convergence);
  const minValue = Math.min(...allValues);
  const maxValue = Math.max(...allValues);
  const span = Math.max(maxValue - minValue, 1);

  clusters.forEach((cluster) => {
    const values = cluster.convergence;
    ctx.beginPath();
    ctx.strokeStyle = cluster.color;
    ctx.lineWidth = 2;

    values.forEach((value, index) => {
      const x = 36 + (index * (width - 56)) / Math.max(values.length - 1, 1);
      const y = height - 22 - ((value - minValue) * (height - 48)) / span;
      if (index === 0) {
        ctx.moveTo(x, y);
      } else {
        ctx.lineTo(x, y);
      }
    });

    ctx.stroke();
  });

  ctx.fillStyle = "#607080";
  ctx.font = "12px system-ui, sans-serif";
  ctx.fillText(`Best cost range: ${minValue.toFixed(1)} - ${maxValue.toFixed(1)}`, 38, 18);
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  optimize();
});

document.querySelector("#add-order").addEventListener("click", () => {
  state.newOrder = {
    x: valueOf("order-x"),
    y: valueOf("order-y"),
    demand: valueOf("order-demand"),
    time_start: valueOf("order-start"),
    time_end: valueOf("order-end"),
  };
  dynamicStatus.textContent = "Dynamic order ready. Re-optimizing...";
  optimize();
});

document.querySelector("#clear-order").addEventListener("click", () => {
  state.newOrder = null;
  optimize();
});

optimize();
