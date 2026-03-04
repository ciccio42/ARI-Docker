import { Manager } from "https://cdn.socket.io/4.7.5/socket.io.esm.min.js";
console.log("creating....")
const ip = location.host
const host = "http://" + ip
const manager = new Manager(host, {reconnection: false})
const service = manager.socket("/");

service.on("error", (e) => {
    console.error(e)
});


service.on("page_changed", function(){
    location.reload()
})