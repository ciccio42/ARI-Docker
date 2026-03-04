
function change_background(language){
    if(language == 'Italian'){
        document.body.style.backgroundImage = `url(css/img/Background_it.png)`;
    }else if(language == 'English'){
        document.body.style.backgroundImage = `url(css/img/Background_en.png)`;
    }
}

function highlightAiMove(move) {
    var board = document.getElementById('table');
    if(board){
        var values = move.replace(/[()]/g, "").split(",").map(Number);
        var table = board.children[0];
        table.children[values[1]].children[values[0]].setAttribute('class', 'ai blink');
    }
}

function update_pepper_score(){
    var score = document.getElementById("ai-score");
    score.textContent = String(parseInt(score.textContent)+1);
}

function update_player_score(){
    var score = document.getElementById("player-score");
    score.textContent = String(parseInt(score.textContent)+1);
}

gameMode = 'touch';
function changeGameMode(){
    if(gameMode == 'touch'){
        gameMode = 'hand';
        console.log('Raised touch event');
        ALTabletBinding.raiseEvent(`game_mode_clicked_${gameMode}`);
        return;
    }
    if(gameMode == 'hand'){
        gameMode = 'touch';
        console.log('Raised hand event');
        ALTabletBinding.raiseEvent(`game_mode_clicked_${gameMode}`);
    }
}
function changeGameModeView(game_mode){
    if(game_mode == 'hand'){
        document.getElementById('game_mode').setAttribute('src','css/img/hands.png');
        document.getElementById("player_box").style.display='flex';
    }
    else if(game_mode == 'touch'){
        document.getElementById('game_mode').setAttribute('src','css/img/touch-screen.png');
        document.getElementById("player_box").style.display='none';
    }
}

function addEventToMode() {
    var mode = document.getElementById("game_mode");
    
    if (mode) {
        mode.setAttribute('onclick', "changeGameMode()");
    } else {
        console.error(`Elemento non trovato.`);
    }
}

var handleTouchMove, handleTouchEnd;

function removeTableListeners(table){
    if(table){
        if(handleTouchMove){
            table.removeEventListener('touchmove', handleTouchMove);
        }
        if(handleTouchEnd){
            table.removeEventListener('touchend', handleTouchEnd);
        }
    }
}

function tableEventsSetup(){
    const board = document.getElementById('board');
    const table = document.getElementById('table');
    const preview = document.getElementById('preview');
    const columnCount = 7;
    
    if(table){
        removeTableListeners(table);
        handleTouchMove = function(event) {

            event.preventDefault(); 
            const touch = event.touches[0];
            const x = touch.clientX;

            const tableRect = table.getBoundingClientRect();
            const relativeX = x - tableRect.left;

            const colWidth = tableRect.width / columnCount; 
            const colIndex = Math.floor(relativeX / colWidth);

            if (colIndex >= 0 && colIndex < columnCount) {
                const firstRowCells = document.querySelectorAll('tbody tr:first-child td');
                const cell = firstRowCells[colIndex];
                const rect = cell.getBoundingClientRect();

                preview.style.left = `${rect.left + rect.width / 2 - preview.offsetWidth / 2}px`; 
                preview.style.top = `${rect.top - preview.offsetHeight}px`;
                preview.style.display = 'block';
            }
        };

        handleTouchEnd = function(event) {

            preview.style.display = 'none';
            event.stopPropagation();

            const touch = event.changedTouches[0];
            const x = touch.clientX;

            const tableRect = table.getBoundingClientRect();
            const relativeX = x - tableRect.left;

            const colWidth = tableRect.width / columnCount; 
            const colIndex = Math.floor(relativeX / colWidth);


            if (colIndex >= 0 && colIndex < columnCount) {
                ALTabletBinding.raiseEvent(`touch_move_${colIndex}`);
                console.log('Raised board event');
            }
        };
        table.addEventListener('touchmove', handleTouchMove);
        table.addEventListener('touchend', handleTouchEnd);
    }else{
        alert('Table not exist');
    }

}

function updateBoard(board) {
    document.getElementById('table').innerHTML = board; 
    tableEventsSetup();
}

function clear_game_state(){
    var table = document.getElementById("table");

    const allCells = table.getElementsByTagName("td");
    for (var i = 0; i < allCells.length; i++) {
        console.log(allCells[i]);
        allCells[i].setAttribute("class", "");
    }
    document.getElementById('result').style.display = 'none';
    document.getElementById('sad').style.display = 'none';
    document.getElementById('happy').style.display = 'none';
    document.getElementById('draw').style.display = 'none';
    var score_pepper = document.getElementsByClassName("ai-score")[0];
    var score_player = document.getElementsByClassName("player-score")[0];
    score_pepper.textContent = String(0);
    score_player.textContent = String(0);
    tableEventsSetup();
}

function clear_board(){
    var table = document.getElementById("table");
    const allCells = table.getElementsByTagName("td");
    for(var i=0; i < allCells.length; i++){
        console.log("I'am cleaning the board");
        allCells[i].setAttribute("class","");
    }
    document.getElementById('result').style.display = 'none';
    document.getElementById('sad').style.display = 'none';
    document.getElementById('happy').style.display = 'none';
    document.getElementById('draw').style.display = 'none';
    tableEventsSetup();
}

function show_prize(winner_id){
    if(winner_id == 1){
        document.getElementById('result').style.display = 'block';  
        document.getElementById('sad').style.display = 'block';  
    }else if(winner_id == 0){
        document.getElementById('result').style.display = 'block';  
        document.getElementById('happy').style.display = 'block';
    }
    else{
        document.getElementById('result').style.display = 'block';  
        document.getElementById('draw').style.display = 'block';
    }
}

function hide_prize(){
    document.getElementById('result').style.display = 'none';  
    document.getElementById('happy').style.display = 'none';
    document.getElementById('sad').style.display = 'none';  
    document.getElementById('draw').style.display = 'none';
}

function show_emoji(winner){
    show_prize(winner);
    setTimeout(function() {
        hide_prize(); 
    }, 2000);
}

