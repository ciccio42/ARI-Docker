function show_choice(choice){
    var elem = document.createElement("img");
    divp = document.getElementsByClassName("pepper_box")[0];
    if (divp.childElementCount == 2){
        elem.src = `css/img/${choice}.png`
        elem.setAttribute("height", "250");
        elem.setAttribute("width", "250");
        elem.setAttribute("alt", "Player Choice");
        elem.setAttribute("class", "pepper-c");
        elem.style.marginTop = '10%';
        elem.style.marginLeft = '8%';
        divp.appendChild(elem);
    } else{
        elem = document.getElementsByClassName("pepper-c")[0];
        elem.src = `css/img/${choice}.png`
    }
}

function change_background(language){
    document.body.style.backgroundImage = `url(css/img/Background_${language}.png)`;
}

function clear_choice(){
    divp = document.getElementsByClassName("pepper-c")[0];
    divp.remove()
}

function getRandomGesture() {
    const gestures = ["1", "2", "3"]; // ['Rock', 'Paper', 'Scissor']
    const randomNum = Math.floor(Math.random() * gestures.length);
    return gestures[randomNum];
}

function update_pepper_score(){
    var score = document.getElementsByClassName("pepper_score")[0];
    score.textContent = String(parseInt(score.textContent)+1)
}

function update_player_score(){
    var score = document.getElementsByClassName("player_score")[0];
    score.textContent = String(parseInt(score.textContent)+1)
}

function wait_player(){
    var divh = document.getElementsByClassName("hourglass")[0];
    var img = document.createElement("img");
    img.src= "css/img/hourglass.gif";
    if (!divh.hasChildNodes()){
        divh.appendChild(img);
    }
    
}

function clear_hourglass(){
    var divh = document.getElementsByClassName("hourglass")[0];
    if (divh.hasChildNodes()){
        divh.removeChild(divh.children[0])
    }
}

function show_prize(winner){
    var prize1 = document.getElementsByClassName("pepper_prize")[0];
    var prize2 = document.getElementsByClassName("player_prize")[0];

    if (winner == 1){        
        prize1.style.visibility = "visible";    
    } else {
        prize2.style.visibility = "visible";
    }
}

function hide_prize(){
    var prize1 = document.getElementsByClassName("pepper_prize")[0];
    var prize2 = document.getElementsByClassName("player_prize")[0];

    if (prize1.style.visibility == "visible"){
        prize1.style.visibility = "hidden";  
    } else {
        prize2.style.visibility = "hidden";
    }
}

function show_medal(winner){
    show_prize(winner);
    setTimeout(function() {
        hide_prize(); 
    }, 2000);
}

function wait_for_p(){
    timeLeft = 3;
    setTimeout(countdown, 1000, timeLeft);
}

function countdown(timeLeft) {    
    console.log(timeLeft);
    document.getElementsByClassName("seconds")[0].textContent = String( timeLeft );
    timeLeft--;

    if (timeLeft > 0) {
        setTimeout(countdown, 1000, timeLeft);
    }
    else {
        setTimeout(clear_wait, 1000);
    }
}

function clear_wait(){
    document.getElementsByClassName("seconds")[0].textContent = "";
}

function clear_score(){
    var score_pepper = document.getElementsByClassName("pepper_score")[0];
    var score_player = document.getElementsByClassName("player_score")[0];
    score_pepper.textContent = String(0)
    score_player.textContent = String(0)
}
