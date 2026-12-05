const chessBoardGrid = document.getElementsByClassName("chessboard-grid")[0],
          chessPiecesGrid = document.getElementsByClassName("chesspieces-grid")[0],
          dropdownBtn = document.getElementsByClassName("pastchessboarddorpbtn")[0],
          dropdownContainer = document.getElementsByClassName("dropdown-container")[0],
          kingdependBtns = Array.from(document.getElementsByClassName("kingdependentbtns-container")[0].children),
          aiTxt = document.getElementsByClassName("airesponsetxt")[0],
    	typeNameMap = new Map([["white-pawn",[0,0]],["white-knight",[0,1]],["white-bishop",[0,2]],["white-rook",[0,3]],["white-queen",[0,4]],["white-king",[0,5]],["black-pawn",[1,0]],["black-knight",[1,1]],["black-bishop",[1,2]],["black-rook",[1,3]],["black-queen",[1,4]],["black-king",[1,5]]]);
const pieceNames = ["white-pawn","white-knight","white-bishop","white-rook","white-queen","white-king","black-pawn","black-knight","black-bishop","black-rook","black-queen","black-king"];
var chessboard = [[],[],[],[],[],[],[],[]],
        chesspieces= [[],[]],
        selectedPiece = "none",
        selectedColor = "none",
        selectedMoveColor = "",
        kings = new Map([["white-king",[false,null]],["black-king",[false,null]]]);

for(let chessRow = 0; chessRow < 8; ++chessRow){
    for(let chessCol = 0, letters = ["a","b","c","d","e","f","g","h"]; chessCol < 8; ++chessCol){
        chessboard[chessCol][chessRow] = document.createElement("button");
        chessBoardGrid.appendChild(chessboard[chessCol][chessRow]);
        chessboard[chessCol][chessRow].id = letters[chessCol] + (8-chessRow);
        if((chessCol+chessRow)%2==0){
            chessboard[chessCol][chessRow].className = "chesssquare white nopiece";
        } else {
            chessboard[chessCol][chessRow].className = "chesssquare black nopiece";
        }
        if(chessCol == 0) {
            let numEle = document.createElement("div");
            numEle.className = "chessboard-number";
            numEle.innerText = (8-chessRow);
            chessboard[chessCol][chessRow].appendChild(numEle);
        }
        if(chessRow == 7) {
            let letterEle = document.createElement("div");
            letterEle.className = "chessboard-letter";
            letterEle.innerText = letters[chessCol];
            chessboard[chessCol][chessRow].appendChild(letterEle);
        }
    }
}
for(let pieceColor = 0, colors = ["white","black"]; pieceColor < 2; ++pieceColor){
    for(let pieceType = 0, types = ["pawn","knight","bishop","rook","queen","king"]; pieceType < 6; ++pieceType){
    chesspieces[pieceColor][pieceType] = document.createElement("button");
    chesspieces[pieceColor][pieceType].className = "chesssquare " + colors[pieceColor] + " " + colors[pieceColor] + "-" + types[pieceType]; //Add when added imgs for pieces
    chessPiecesGrid.appendChild(chesspieces[pieceColor][pieceType]);
    }
}
  
function unselectPiece(){
    if(selectedPiece != "none"){
        let pos = typeNameMap.get(selectedPiece);
    chesspieces[pos[0]][pos[1]].style.filter = "brightness(1)";
    selectedPiece = "none";
    }
}
function selectPiece(selectedPieceClasses){
    if(selectedPiece != "none") unselectPiece();

    selectedPiece = selectedPieceClasses[2];
    let pos = typeNameMap.get(selectedPieceClasses[2]);
    chesspieces[pos[0]][pos[1]].style.filter = "brightness(0.7)";
}
function checkTwoKings(){
    if (kings.get("white-king")[0] && kings.get("black-king")[0]){
        kingdependBtns.forEach(button => button.disabled = false);
    } else {
        kingdependBtns.forEach(button => button.disabled = true);
    }
}
function clearBoard(){
    chessboard.forEach(chessCol => {
        chessCol.forEach(square => {
            if(square.classList.contains("nopiece")) return;
            square.classList.replace(square.classList[2], "nopiece");
        });
    });
    kings.set("white-king", [false,null]);
    kings.set("black-king", [false,null]);
    aiTxt.innerText = "";
}
function viewOnlyScreen(){
    chessBoardGrid.classList.add("view-only");
    chessPiecesGrid.classList.add("is-hidden");
    dropdownContainer.classList.remove("is-open");
    kingdependBtns[0].parentElement.classList.add("is-hidden");
}

chessBoardGrid.addEventListener("click", (event) => {
    const chessSquare = event.target.closest(".chesssquare");
    if(!chessSquare) return;
    if(selectedPiece != "none"){
        if(chessSquare.classList[2].slice(-4) == "king") kings.set(chessSquare.classList[2], [false,null]);
        if(selectedPiece.slice(-4) == "king"){
            if(kings.get(selectedPiece)[0]) kings.get(selectedPiece)[1].classList.replace(selectedPiece, "nopiece");
            kings.set(selectedPiece, [true, chessSquare]);
        }
        checkTwoKings();
        chessSquare.classList.replace(chessSquare.classList[2], selectedPiece);
        unselectPiece();
    }
});

chessBoardGrid.addEventListener("contextmenu", (event) => {
    const chessSquare = event.target.closest(".chesssquare");
    if(!chessSquare) return;
    event.preventDefault();
    if(chessSquare.classList[2] != "nopiece"){
        selectPiece(chessSquare.classList);
    }
});

chessBoardGrid.addEventListener("auxclick", (event) => {
    if(event.button != 1) return;
    const chessSquare = event.target.closest(".chesssquare");
    if(!chessSquare) return;
    event.preventDefault();
    if(chessSquare.classList[2] != "nopiece"){
        if(chessSquare.classList[2].slice(-4) == "king") {
            kings.set(chessSquare.classList[2], [false,null]);
            checkTwoKings();
        }
        chessSquare.classList.replace(chessSquare.classList[2], "nopiece");
    }
});

chessPiecesGrid.addEventListener("click", (event) => {
    const piece = event.target.closest(".chesssquare");
    if(piece) selectPiece(piece.classList);
});

dropdownBtn.onclick = () => {
    dropdownContainer.classList.toggle("is-open");
}

kingdependBtns[0].onclick = () => {
    if(selectedColor != "none"){
        const chesspositions = pieceNames.map(pieceName =>
            chessboard.flat().filter(square => square.classList.contains(pieceName)).map(square => square.id)
        );
        aiTxt.innerText = "Ai is thinking...";
        fetch("/api/chessboards", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({chesspositions: chesspositions, color: selectedMoveColor})
        }).then(async response => {
            const result = await response.json();
            if(!response.ok) throw new Error(result.error || "Unable to create chess configuration");
            const temp = document.createElement("button");
            temp.className = "pastchessboards";
            temp.dataset.chessconfigId = result.id;
            temp.innerText = "Chessboard #" + result.id;
            dropdownContainer.appendChild(temp);
            aiTxt.innerText = result.airesponse;
            viewOnlyScreen();
        }).catch(error => {
            aiTxt.innerText = error.message || "Unable to create chess configuration. Please try again.";
            console.error(error);
        });
        selectedColor.classList.toggle('selected', false);
        selectedColor = "none";
    }
}

for(let numColor = 1; numColor < 3; ++numColor){
    kingdependBtns[numColor].onclick = () => {
        kingdependBtns[numColor].classList.toggle('selected', true);
        kingdependBtns[3-numColor].classList.toggle('selected',false);
        selectedColor = kingdependBtns[numColor];
        selectedMoveColor = numColor == 1 ? "Black" : "White";
    }
}

dropdownContainer.addEventListener("click", (event) => {
    const button = event.target.closest(".pastchessboards");
    if(button){
        if(!button.dataset.chessconfigId){
            clearBoard();
            chessBoardGrid.classList.remove("view-only");
            chessPiecesGrid.classList.remove("is-hidden");
            dropdownContainer.classList.remove("is-open");
            checkTwoKings();
            kingdependBtns[0].parentElement.classList.remove("is-hidden");
        } else {
            clearBoard();
            fetch("/api/chessboards")
                .then(async response => {
                    if(!response.ok) throw new Error("Unable to load chess configurations");
                    return response.json();
                })
                .then(projects => {
                    const project = projects.find(item => item.id == button.dataset.chessconfigId);
                    if(!project) throw new Error("Chess configuration not found");
                    project.chesspositions.forEach((squares, index) => {
                        squares.forEach(squareId => {
                            const chessSquareId = typeof squareId === "string" && squareId.length > 2
                                ? squareId.slice(-2)
                                : squareId;
                            const square = chessboard.flat().find(candidate => candidate.id == chessSquareId);
                            if(square) {
                                square.classList.replace(square.classList[2], pieceNames[index]);
                                if(pieceNames[index].slice(-4) == "king") {
                                    kings.set(pieceNames[index], [true, square]);
                                }
                            }
                        });
                    });
                    aiTxt.innerText = project.airesponse;
                    checkTwoKings();
                    viewOnlyScreen();
                })
                .catch(error => {
                    aiTxt.innerText = "Unable to load chess configuration. Please try again.";
                    console.error(error);
                });
        }
    }
});