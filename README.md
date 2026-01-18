# 📦 Automated QR Inventory Digitizer

An automated Python tool designed to digitize physical asset tags (QR codes) from bulk PDF print files into a searchable, indexed database. 

**Developed to eliminate manual cropping errors in high-volume logistics operations.**

## 🚀 The Problem
Logistics fleets often receive asset tags in bulk PDF sheets (700+ tags per file). 
* **Manual Slicing:** Manually cropping these for digital records takes hours.
* **Human Error:** Renaming thousands of files manually leads to mismatch errors (e.g., File `4050.jpg` assigned to Asset `4055`).

## 🛠️ The Solution
This script automates the entire "Physical to Digital" conversion process:
1.  **Smart Detection:** Automatically detects the grid boundaries of the PDF (ignoring headers/margins).
2.  **Precision Slicing:** Crops each QR code into a standalone image.
3.  **Auto-Indexing:** Reads the sequential logic and renames files automatically (e.g., `00015751.jpg`).
4.  **Blank Detection:** Uses Image Statistics to skip empty or blank slots on the paper.

## ⚙️ Tech Stack
* **Python 3.10+**
* **PyMuPDF (Fitz):** For high-speed PDF rendering.
* **Pillow (PIL):** For image processing and blank-slot detection.
* **Google Colab Integration:** Built for cloud-based execution.

## 📋 Usage
1.  Upload the bulk PDF containing asset tags.
2.  Enter the `Start ID` (the number on the first sticker).
3.  The script processes **700+ assets in <20 seconds**.
4.  Downloads a structured `.zip` file ready for the database.

---
*Note: This is a sanitized version of a tool deployed for a logistics fleet management project.*
