# 🚚 Route Optimization for Seamless Delivery Operations

> **An Intelligent Logistics Optimization System using K-Means Clustering and Ant Colony Optimization (ACO) for solving the Capacitated Vehicle Routing Problem with Time Windows (CVRPTW).**

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![Status](https://img.shields.io/badge/Project-Completed-brightgreen)
![License](https://img.shields.io/badge/License-MIT-green)

---

# 📖 Overview

Efficient route planning is one of the biggest challenges in modern logistics. As the number of deliveries increases, manual planning becomes inefficient, resulting in longer travel distances, higher fuel consumption, delayed deliveries, and increased operational costs.

This project presents an intelligent delivery route optimization system that combines **Machine Learning** and **Swarm Intelligence** to generate optimized delivery routes while considering:

* Vehicle Capacity
* Delivery Time Windows
* Multiple Delivery Clusters
* Dynamic Incoming Orders
* Fleet Performance Analysis

The system provides an interactive **Streamlit Dashboard** for visualizing optimized routes and delivery statistics.

---

# 🎯 Project Objectives

* Minimize total travel distance
* Reduce delivery cost
* Optimize vehicle utilization
* Handle vehicle capacity constraints
* Respect customer delivery time windows
* Support dynamic order insertion
* Provide an intuitive dashboard for visualization

---

# ✨ Features

## 📍 Customer Clustering

Customers are automatically divided into geographical clusters using **K-Means Clustering**, allowing efficient fleet assignment.

---

## 🐜 Ant Colony Optimization (ACO)

Each cluster is optimized using **Ant Colony Optimization**, inspired by the food-searching behavior of real ants.

The algorithm:

* Builds candidate routes
* Updates pheromone trails
* Learns better paths over iterations
* Produces near-optimal delivery sequences

---

## 🚛 CVRPTW Solver

The project solves the **Capacitated Vehicle Routing Problem with Time Windows (CVRPTW)** by considering:

* Vehicle capacity limits
* Delivery time constraints
* Distance minimization
* Penalty for late deliveries

---

## 🔄 Dynamic Route Optimization

The system supports **real-time incoming orders**.

Whenever a new customer request arrives:

* Nearest cluster is identified
* Route is re-optimized
* Distance changes are calculated
* Vehicle requirement is updated automatically

---

## 📊 Interactive Dashboard

The Streamlit dashboard provides:

* Customer distribution
* Cluster visualization
* Optimized fleet routes
* Cluster-wise statistics
* Fleet summary
* Dynamic order simulation
* Performance comparison
* ACO convergence graphs

---

# 🧠 Technologies Used

| Technology              | Purpose               |
| ----------------------- | --------------------- |
| Python                  | Core Development      |
| Streamlit               | Interactive Dashboard |
| NumPy                   | Numerical Computing   |
| Pandas                  | Data Processing       |
| Matplotlib              | Data Visualization    |
| Scikit-learn            | K-Means Clustering    |
| Ant Colony Optimization | Route Optimization    |

---

# ⚙️ Optimization Workflow

```
Generate Customer Data
          │
          ▼
Perform K-Means Clustering
          │
          ▼
Assign Customers to Vehicles
          │
          ▼
Run Ant Colony Optimization
          │
          ▼
Apply Capacity Constraints
          │
          ▼
Apply Time Window Constraints
          │
          ▼
Generate Optimized Routes
          │
          ▼
Fleet Performance Analysis
          │
          ▼
Dynamic Order Update
```

---

# 📂 Project Structure

```
Route-Optimization/
│
├── dashboard.py
├── optimizer.py
├── requirements.txt
├── README.md
│
├── assets/
│   ├── dashboard.png
│   ├── routes.png
│   ├── convergence.png
│
└── screenshots/
```

---

# 🚀 Installation

Clone the repository

```bash
git clone https://github.com/yourusername/Route-Optimization.git
```

Move into the project folder

```bash
cd Route-Optimization
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the dashboard

```bash
streamlit run dashboard.py
```

---

# 📈 Sample Results

The proposed optimization system demonstrates:

* Efficient customer clustering
* Optimized vehicle allocation
* Reduced travel distance
* Capacity-compliant routes
* Time-window-aware deliveries
* Dynamic route updates for new orders
* Fast execution suitable for medium-scale logistics problems

---

# 📸 Dashboard Preview

Replace the following placeholders with screenshots after uploading them.

```
Dashboard Home

Fleet Optimized Routes

Cluster Performance

ACO Convergence

Dynamic Route Update
```

---

# 🔬 Future Enhancements

* Real-world map integration
* Google Maps API support
* OpenStreetMap routing
* Live traffic optimization
* GPS tracking
* Genetic Algorithm comparison
* Particle Swarm Optimization
* Reinforcement Learning based routing
* Multiple warehouse support
* Electric Vehicle routing
* Cloud deployment

---

# 👨‍💻 Authors

**Aryan Samrat**

B.Tech Computer Science & Engineering

Netaji Subhas University of Technology (NSUT)

---

**Siddhant Raaj**

B.Tech Computer Science & Engineering

Netaji Subhas University of Technology (NSUT)

---

# 🎓 Academic Information

**Project Title**

**Route Optimization for Seamless Delivery Operations**

Submitted in partial fulfillment of the requirements for the Bachelor of Technology (B.Tech.) degree in Computer Science and Engineering, Netaji Subhas University of Technology (NSUT).

---

# ⭐ Acknowledgement

We sincerely thank our project supervisor and the Department of Computer Science & Engineering, NSUT, for their valuable guidance and support throughout the development of this project.

---

## 📜 License

This project is intended for **academic and educational purposes**.

---

## ⭐ If you found this project helpful, consider giving it a star!
