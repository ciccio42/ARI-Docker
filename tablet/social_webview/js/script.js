function updateView(toShowId) {
    tabs = document.querySelectorAll(".tab");
    for(i=0;i<tabs.length;i++){
        button = document.getElementById("btn_"+tabs[i].id);
        if(tabs[i].id === toShowId) {
            tabs[i].style.display = "block";
            button.classList.add("tab-active");
            button.classList.remove("view-cng");
        } else {
            tabs[i].style.display = "none";
            button.classList.remove("tab-active");
            button.classList.add("view-cng");
        } 
    }    
}

function addMessage(message, type) {
    canvas = document.getElementById("msg-canvas");
    cont_node = document.createElement("div");
    cont_node.classList.add("msg");
    cont_node.classList.add(type);
    p_node = document.createElement("p");
    text_node = document.createTextNode(message);
    p_node.appendChild(text_node)
    cont_node.appendChild(p_node);
    canvas.appendChild(cont_node, canvas.firstChild);
    if(canvas.childElementCount > 2) canvas.removeChild(canvas.children[0]);
}

function addUserMessage(message) {
    addMessage(message, "usr-msg");
}

function addPepperMessage(message) {
    addMessage(message, "ppr-msg");
}

function lastReceivedMessage(message) {
    canvas = document.querySelector("#transcript");
    canvas.innerText = message;
}

function addUsername(username){
    userp = document.getElementById("username");
    if (username == "unknown" || username == "System Information"){
      userp.innerHTML  = "";
      return;
    }
    
    userp.innerHTML  = username + ":";
}

function showPopup(message) {
    if(message) {
        document.querySelector("#popup > p").innerText = message;
    }
    document.getElementById("popup").style.display = "block";
}

function hidePopup() {
    document.getElementById("popup").style.display = "none";
}

function updateLastText(colorClass, nodeName, message) {
    node = document.createElement("p");
    node.classList.add(colorClass);
    textnode = document.createTextNode("["+nodeName+"] " + message);
    node.appendChild(textnode);
    console = document.getElementById("console");
    console.appendChild(node);
    if(console.childElementCount >= 15) console.removeChild(console.children[0]);
}

function updateStateText(message) {
    state_element = document.getElementById("state")
    state_element.innerText = message
}

function updateStateIcon(state){
    base_path = "css/assets/"
    switch (state){
        case "wait":
            path = "sad.png"
            break;
        case "thinking":
            path = "think.png"
            break;
        case "search":
            path = "search.png"
            break;
        case "idle":
            path = "sleep.png"
            break;
        case "speaking":
            path = "speak.png"
            break;
        case "engaged":
            path = "engaged.png"
            break;
        default:
            path = "ai.png"
    }
    path = base_path + path
    img = document.getElementById("ai_icon")
    img.src = path
}

function updateState(state, text){
    updateStateText(text)
    updateStateIcon(state)
}

function updateDetectorText(text){
    element = document.getElementById("detector_text")
    element.innerText = text
}