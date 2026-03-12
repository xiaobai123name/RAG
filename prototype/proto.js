const navButtons = document.querySelectorAll("[data-page-target]");
const pages = document.querySelectorAll(".page");
const pageJumpButtons = document.querySelectorAll("[data-page-jump]");

const loggedToggle = document.getElementById("state-logged");
const docsToggle = document.getElementById("state-has-docs");
const graphToggle = document.getElementById("state-has-graph");
const quizToggle = document.getElementById("state-has-quiz");

const homeGuest = document.getElementById("home-guest");
const homeDashboard = document.getElementById("home-dashboard");
const chatEmpty = document.getElementById("chat-empty");
const chatMainContent = document.getElementById("chat-main-content");
const graphEmptyView = document.getElementById("graph-empty-view");
const graphBuiltView = document.getElementById("graph-built-view");
const quizEmptyView = document.getElementById("quiz-empty-view");
const quizActiveView = document.getElementById("quiz-active-view");

function showPage(pageId) {
  pages.forEach(page => page.classList.toggle("active", page.id === pageId));
  navButtons.forEach(btn => btn.classList.toggle("active", btn.dataset.pageTarget === pageId));
}

function syncGlobalState() {
  homeGuest.classList.toggle("hidden", loggedToggle.checked);
  homeDashboard.classList.toggle("hidden", !loggedToggle.checked);
  chatEmpty.classList.toggle("hidden", docsToggle.checked);
  chatMainContent.classList.toggle("hidden", !docsToggle.checked);
  graphEmptyView.classList.toggle("hidden", graphToggle.checked);
  graphBuiltView.classList.toggle("hidden", !graphToggle.checked);
  quizEmptyView.classList.toggle("hidden", quizToggle.checked);
  quizActiveView.classList.toggle("hidden", !quizToggle.checked);
}

navButtons.forEach(btn => btn.addEventListener("click", () => showPage(btn.dataset.pageTarget)));
pageJumpButtons.forEach(btn => btn.addEventListener("click", () => showPage(btn.dataset.pageJump)));
[loggedToggle, docsToggle, graphToggle, quizToggle].forEach(el => el.addEventListener("change", syncGlobalState));

document.getElementById("toggle-login-view").addEventListener("click", () => {
  loggedToggle.checked = !loggedToggle.checked;
  syncGlobalState();
});

document.querySelectorAll(".tab-row").forEach(row => {
  row.addEventListener("click", event => {
    const button = event.target.closest(".tab-btn");
    if (!button) return;
    const container = row.parentElement;
    row.querySelectorAll(".tab-btn").forEach(btn => btn.classList.toggle("active", btn === button));
    container.querySelectorAll(".tab-panel").forEach(panel => panel.classList.toggle("active", panel.id === button.dataset.tabTarget));
  });
});

const chatPageTitle = document.getElementById("chat-page-title");
const chatPageDesc = document.getElementById("chat-page-desc");
const chatProgressBox = document.getElementById("chat-progress-box");
const chatSources = document.getElementById("chat-sources");
const assistantLabel = document.getElementById("assistant-label");
const assistantContent = document.getElementById("assistant-content");
const socraticSummaryBox = document.getElementById("socratic-summary-box");

document.querySelectorAll("[data-chat-mode]").forEach(button => {
  button.addEventListener("click", () => {
    document.querySelectorAll("[data-chat-mode]").forEach(btn => btn.classList.toggle("active", btn === button));
    const isSocratic = button.dataset.chatMode === "socratic";
    chatPageTitle.textContent = isSocratic ? "苏格拉底对话" : "普通问答";
    chatPageDesc.textContent = isSocratic ? "不直接给答案，而是通过追问帮助用户自己推导。" : "直接回答问题，并在需要时展示引用来源。";
    chatProgressBox.classList.toggle("hidden", !isSocratic);
    chatSources.classList.toggle("hidden", isSocratic);
    socraticSummaryBox.classList.toggle("hidden", !isSocratic);
    assistantLabel.textContent = isSocratic ? "导师" : "助手";
    assistantContent.textContent = isSocratic
      ? "如果把“检测阳性”看作新证据，那它改变的会是哪一个概率量？先说说你的原始判断和修正后的判断。"
      : "可以把它理解成“看见新证据后，如何重新修正原先判断”的公式。";
  });
});

const chatInput = document.getElementById("chat-input-text");
document.getElementById("chat-send").addEventListener("click", () => {
  if (!chatInput.value.trim() || chatMainContent.classList.contains("hidden")) return;
  const userMsg = document.createElement("article");
  userMsg.className = "chat-message user";
  userMsg.innerHTML = `<div class="meta">用户</div>${chatInput.value.trim()}`;
  const aiMsg = document.createElement("article");
  aiMsg.className = "chat-message";
  const socratic = document.querySelector("[data-chat-mode].active").dataset.chatMode === "socratic";
  aiMsg.innerHTML = socratic
    ? `<div class="meta">导师</div>先回答一个更小的问题：如果先验概率很低，为什么不能只因为检测阳性就断定“一定患病”？`
    : `<div class="meta">助手</div>这里会继续追加一轮基于当前文档范围的回答，并保留来源折叠区。`;
  chatMainContent.append(userMsg, aiMsg);
  chatInput.value = "";
});

const processSteps = [
  ["正在保存文件...", "12%"],
  ["正在创建记录...", "24%"],
  ["正在解析文档内容...", "38%"],
  ["正在智能分块...", "54%"],
  ["正在向量化...", "82%"],
  ["处理完成", "100%"]
];

document.getElementById("simulate-process").addEventListener("click", () => {
  const panel = document.getElementById("process-panel");
  const step = document.getElementById("process-step");
  const bar = document.getElementById("process-bar");
  const log = document.getElementById("process-log");
  panel.classList.remove("hidden");
  processSteps.forEach(([text, width], index) => {
    setTimeout(() => {
      step.textContent = text;
      bar.style.width = width;
      log.textContent = `当前步骤：${text}`;
    }, index * 500);
  });
});

function setQuizState(active) {
  quizToggle.checked = active;
  syncGlobalState();
}

document.getElementById("toggle-quiz-state").addEventListener("click", () => setQuizState(!quizToggle.checked));
document.getElementById("start-quiz").addEventListener("click", () => setQuizState(true));
document.getElementById("start-topic-quiz").addEventListener("click", () => setQuizState(true));
document.getElementById("submit-quiz").addEventListener("click", () => document.getElementById("quiz-result").classList.remove("hidden"));

document.querySelectorAll(".option").forEach(option => {
  option.addEventListener("click", () => {
    const input = option.querySelector("input");
    option.parentElement.querySelectorAll(".option").forEach(item => {
      if (input.type === "radio") item.classList.remove("selected");
    });
    option.classList.toggle("selected");
    input.checked = true;
  });
});

function setGraphState(active) {
  graphToggle.checked = active;
  syncGlobalState();
}

document.getElementById("build-graph-btn").addEventListener("click", () => setGraphState(!graphToggle.checked));

const entityDetail = document.getElementById("entity-detail");
const entityContent = {
  bayes: ["贝叶斯公式", "公式", "用于根据新证据修正原先判断，是连接先验概率、似然和后验概率的核心公式。"],
  posterior: ["后验概率", "概念", "表示观察到新证据之后，对某个事件或假设的更新概率判断。"],
  prior: ["先验概率", "概念", "表示在没有观察到新证据之前，对事件发生可能性的初始判断。"]
};

document.querySelectorAll(".node, [data-entity-target]").forEach(item => {
  item.addEventListener("click", () => {
    const key = item.dataset.entity || item.dataset.entityTarget;
    const [title, type, desc] = entityContent[key] || entityContent.bayes;
    document.querySelectorAll(".node").forEach(node => node.classList.toggle("active", node.dataset.entity === key));
    entityDetail.innerHTML = `<h4>${title}</h4><p class="muted">类型：${type}</p><p>${desc}</p>`;
  });
});

document.querySelectorAll("[data-open-modal]").forEach(btn => {
  btn.addEventListener("click", () => document.getElementById(btn.dataset.openModal).classList.add("open"));
});
document.querySelectorAll("[data-close-modal]").forEach(btn => {
  btn.addEventListener("click", () => document.getElementById(btn.dataset.closeModal).classList.remove("open"));
});
document.querySelectorAll(".modal").forEach(modal => {
  modal.addEventListener("click", event => {
    if (event.target === modal) modal.classList.remove("open");
  });
});

syncGlobalState();
