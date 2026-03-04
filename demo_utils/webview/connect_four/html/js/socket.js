import { Manager } from "https://cdn.socket.io/4.7.5/socket.io.esm.min.js";
console.log("creating....");
const ip = location.host;
const host = "http://" + ip;
const manager = new Manager(host, {reconnection: false});
const service = manager.socket("/");

function show(img){
    var img_data = "data:image/png;base64, " + img;
    document.getElementById("rtvg").src=img_data;
}

service.on("error", (e) => {
    console.error(e);
});

service.on("text", function(event) {
    lastReceivedMessage(event.data);
});

service.on("image", function(event) {
    show(event.data);
});

service.on("js", function(event) {
    eval(event.data);
});

service.on ("state", function(event) {
    updateState(event.state, event.text);
    updateDetectorText(event.num_people);
});

service.on("page_changed", function(){
    location.reload();
});