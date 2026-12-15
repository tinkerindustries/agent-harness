---
title: Integrate with Kilo Code
source: https://github.com/deepseek-ai/awesome-deepseek-agent/blob/main/docs/kilo_code.md
fetched: 2026-12-15
---

# Integrate with Kilo Code

Kilo Code is an AI coding assistant available as a CLI and editor extension.

#### 1. Install Kilo Code CLI

- Install [Node.js](https://nodejs.org/en/download/).
- Run the following command in your terminal to install Kilo Code CLI:

```text
npm install -g @kilocode/cli
```

- After installation, run the following command. If the version number is displayed, the installation is successful:

```text
kilo --version
```

#### 2. Run Kilo Code

Enter the project directory and run `kilo`:

```text
cd /path/to/my-project
kilo
```

![](https://raw.githubusercontent.com/deepseek-ai/awesome-deepseek-agent/main/docs/assets/kilo_code_step_1.png)

#### 3. Connect the DeepSeek Provider

- Type `/connect` in the command bar to open the **Connect Provider** panel.

![](https://raw.githubusercontent.com/deepseek-ai/awesome-deepseek-agent/main/docs/assets/kilo_code_step_2.png)

- Search for `deepseek`, select **DeepSeek**, then enter your [DeepSeek API Key](https://platform.deepseek.com/api_keys).

![](https://raw.githubusercontent.com/deepseek-ai/awesome-deepseek-agent/main/docs/assets/kilo_code_step_3.png)

#### 4. Select a DeepSeek Model

- Type `/models` to open the model selector.
- Select one of the available DeepSeek models:
  - DeepSeek Chat
  - DeepSeek Reasoner
  - DeepSeek V4 Flash
  - DeepSeek V4 Pro

![](https://raw.githubusercontent.com/deepseek-ai/awesome-deepseek-agent/main/docs/assets/kilo_code_step_4.png)
