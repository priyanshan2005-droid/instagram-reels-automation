# Instagram Reel Automation Pipeline

A Python-based automation tool designed to streamline the process of posting Instagram Reels. It handles the entire pipeline: reading video links, downloading them, posting them via the official Meta Graph API, and managing temporary cloud storage.

## 🚀 Features

*   **Sequential Posting:** Automatically sorts videos numerically (e.g., `reel2` before `reel10`) to ensure chronological order.
*   **Cloudinary Integration:** Uses Cloudinary to generate a temporary public URL required by the official Meta API.
*   **Auto-Cleanup:** Automatically deletes the video from Cloudinary after a successful post to preserve free-tier storage limits.
*   **Queue Management:** Moves successfully posted videos to a `Posted` folder to prevent duplicate postings.
*   **Bulk Downloading (Optional):** Includes scripts to fetch videos directly from a Google Sheet and extract audio into `.mp3` format.

## 🛠️ Prerequisites

*   **Python 3.x** installed.
*   **FFmpeg** installed (for audio extraction).
*   An **Instagram Professional Account** (Business or Creator).
*   A **Meta Developer App** with `instagram_content_publish` permissions and a valid Access Token.
*   A **Cloudinary Account** (Free tier is sufficient).

## 📦 Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/priyanshan2005-droid/instagram-reel-automation.git
   cd instagram-reel-automation
