const welcomeForm = document.getElementById("welcomeForm");
const nameInput = document.getElementById("nameInput");
const messageArea = document.getElementById("messageArea");

function showMessage(text, type) {
  messageArea.className = `message-area ${type}`;
  messageArea.textContent = text;
}

function handleStart(event) {
  event.preventDefault();

  const name = nameInput.value.trim();

  if (name) {
    showMessage(`${name}님, 환영합니다! AI 앱 개발 실습을 시작해 볼까요?`, "success");
    return;
  }

  showMessage("이름을 입력한 뒤 다시 시도해주세요.", "warning");
  nameInput.focus();
}

welcomeForm.addEventListener("submit", handleStart);
