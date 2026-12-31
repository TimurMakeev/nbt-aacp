// The plugin's menu (Settings), drawn out of iDrive's own XML: pages, rows, texts and which button opens which page. The values and
// what a click does: menu.hpp. Only what neither knows needs something here.
var menu_active = false, menu_xml, menu_values, menu_page, menu_drawn = "", menu_moving = false, menu_timer;
const Menu_Root = "40";   // Settings
const Menu_Ask = { "3301": "[[This ends the web server, and with it this page. It can be enabled again only in iDrive. Go on?]]",
    "731": "[[All settings get their default values. That ends the web server too, and with it this page. Go on?]]" };

const Menu_State = (id) => menu_xml.querySelector('hmiState[id="' + id + '"]');
const Menu_Target = (action) => { const a = menu_xml.querySelector('hmiAction[id="' + action + '"]'); return a && Menu_State(a.getAttribute("target")); };
const Menu_Rows = (state) => [...state.querySelector("components").children];
const Menu_Value = (row) => menu_values.values[row.getAttribute("action")];

const Menu_Captions = {
    "Options marked * apply after System > Reboot": "[[Options marked * apply after System > Reboot]]",
    " (in use, srm)": "[[ (in use, srm)]]",
    "Waiting for connection": "[[Waiting for connection]]",
    "BACK: Return to iDrive": "[[BACK: Return to iDrive]]",
    "Slot A (in use):": "[[Slot A (in use):]]",
    "Slot B:": "[[Slot B:]]",
    "(no entries)": "[[(no entries)]]",
    "Settings": "[[Settings]]",
    "Back": "[[Back]]",
    "All settings get their default values. That ends the web server too, and with it this page. Go on?": "[[All settings get their default values. That ends the web server too, and with it this page. Go on?]]",
    "This ends the web server, and with it this page. It can be enabled again only in iDrive. Go on?": "[[This ends the web server, and with it this page. It can be enabled again only in iDrive. Go on?]]",
    "The menu of the installed version was not found.": "[[The menu of the installed version was not found.]]",
    "None": "[[None]]",
    " (broken)": "[[ (broken)]]",
    " (in use)": "[[ (in use)]]",
    " dB": "[[ dB]]",
    "* Applies after a reboot": "[[* Applies after a reboot]]",
    "* applies after Advanced > Reboot": "[[* applies after Advanced > Reboot]]",
    "500 mA for iPhones that keep reconnecting": "[[500 mA for iPhones that keep reconnecting]]",
    "6WA HUD top line: Street name": "[[6WA HUD top line: Street name]]",
    "6WA: alternative layout (some F10/F11/F15) *": "[[6WA: alternative layout (some F10/F11/F15) *]]",
    "6WA: modern 3D HUD layout": "[[6WA: modern 3D HUD layout]]",
    "6WA: show lane arrows": "[[6WA: show lane arrows]]",
    "6WB: navigation in the HUD *": "[[6WB: navigation in the HUD *]]",
    "About": "[[About]]",
    "Advanced": "[[Advanced]]",
    "Always": "[[Always]]",
    "Android Auto DPI": "[[Android Auto DPI]]",
    "Android Auto instead of CarPlay": "[[Android Auto instead of CarPlay]]",
    "At startup": "[[At startup]]",
    "Audio gain": "[[Audio gain]]",
    "Audio source": "[[Audio source]]",
    "Audio source *: F3 (Online Entertainment)": "[[Audio source *: F3 (Online Entertainment)]]",
    "Automatic": "[[Automatic]]",
    "Automatic (Low Beam)": "[[Automatic (Low Beam)]]",
    "Automatic (Parking Light) *": "[[Automatic (Parking Light) *]]",
    "BMW app icon opens favourite 8": "[[BMW app icon opens favourite 8]]",
    "Buttons": "[[Buttons]]",
    "Car's GPS for the phone's maps *": "[[Car's GPS for the phone's maps *]]",
    "Cluster and HUD": "[[Cluster and HUD]]",
    "Cluster only": "[[Cluster only]]",
    "Color scheme": "[[Color scheme]]",
    "Color scheme: Automatic (Low Beam)": "[[Color scheme: Automatic (Low Beam)]]",
    "Compact": "[[Compact]]",
    "Compatibility": "[[Compatibility]]",
    "Connect automatically when plugged in": "[[Connect automatically when plugged in]]",
    "Day": "[[Day]]",
    "Dead reckoning": "[[Dead reckoning]]",
    "Decode picture in software *": "[[Decode picture in software *]]",
    "Display": "[[Display]]",
    "Driver side": "[[Driver side]]",
    "Driver side: Automatic": "[[Driver side: Automatic]]",
    "ETA + distance": "[[ETA + distance]]",
    "ETA + time": "[[ETA + time]]",
    "Enable MINI screen": "[[Enable MINI screen]]",
    "Enable persistent logging *": "[[Enable persistent logging *]]",
    "Enable SSH and SFTP on port 8000": "[[Enable SSH and SFTP on port 8000]]",
    "Multimedia opens the source list": "[[Multimedia opens the source list]]",
    "Enable web server": "[[Enable web server]]",
    "F6 (as in 2026.12.04)": "[[F6 (as in 2026.12.04)]]",
    "Forward buttons": "[[Forward buttons]]",
    "Forward buttons: None": "[[Forward buttons: None]]",
    "HUD only": "[[HUD only]]",
    "HUD top line": "[[HUD top line]]",
    "Hide the phone's picture (debug)": "[[Hide the phone's picture (debug)]]",
    "Hold BACK to open CarPlay / Android Auto": "[[Hold BACK to open CarPlay / Android Auto]]",
    "Hold voice button for Siri / Assistant": "[[Hold voice button for Siri / Assistant]]",
    "Keep phone connected via Bluetooth *": "[[Keep phone connected via Bluetooth *]]",
    "Large Trip / Vehicle overlay": "[[Large Trip / Vehicle overlay]]",
    "Limit display rate to 30 FPS *": "[[Limit display rate to 30 FPS *]]",
    "Listen to CarPlay / Android Auto": "[[Listen to CarPlay / Android Auto]]",
    "Logging": "[[Logging]]",
    "Logging since the last start": "[[Logging since the last start]]",
    "Logging starts after a reboot": "[[Logging starts after a reboot]]",
    "Logging stops after a reboot": "[[Logging stops after a reboot]]",
    "MEDIA opens current music app": "[[MEDIA opens current music app]]",
    "Mute music during navigation prompts": "[[Mute music during navigation prompts]]",
    "NAV opens current navigation app": "[[NAV opens current navigation app]]",
    "NBT AACP, CarPlay and Android Auto for BMW NBT": "[[NBT AACP, CarPlay and Android Auto for BMW NBT]]",
    "Navigation": "[[Navigation]]",
    "Navigation arrows in cluster / HUD": "[[Navigation arrows in cluster / HUD]]",
    "Never": "[[Never]]",
    "Night": "[[Night]]",
    "No": "[[No]]",
    "Off": "[[Off]]",
    "Open when connected": "[[Open when connected]]",
    "Open when connected: At startup": "[[Open when connected: At startup]]",
    "Overlay position": "[[Overlay position]]",
    "Own arrows instead of BMW's *": "[[Own arrows instead of BMW's *]]",
    "Phone key shows Favourites first": "[[Phone key shows Favourites first]]",
    "Phone map speed limit (may differ from car)": "[[Phone map speed limit (may differ from car)]]",
    "Phone map speed limit: Off": "[[Phone map speed limit: Off]]",
    "Play CarPlay / Android Auto sound as source": "[[Play CarPlay / Android Auto sound as source]]",
    "Prefer street names to road numbers": "[[Prefer street names to road numbers]]",
    "Reboot": "[[Reboot]]",
    "Reboot and use slot B": "[[Reboot and use slot B]]",
    "Reboot head unit and use slot B?": "[[Reboot head unit and use slot B?]]",
    "Reboot head unit now?": "[[Reboot head unit now?]]",
    "Rebooting ...": "[[Rebooting ...]]",
    "Reset": "[[Reset]]",
    "Reset all values?": "[[Reset all values?]]",
    "Reset dead reckoning learning": "[[Reset dead reckoning learning]]",
    "Reset dead reckoning learning?": "[[Reset dead reckoning learning?]]",
    "Restore audio source when disconnected": "[[Restore audio source when disconnected]]",
    "Resume playback when coming back": "[[Resume playback when coming back]]",
    "Resume playback when connected": "[[Resume playback when connected]]",
    "Rounded corners in CarPlay": "[[Rounded corners in CarPlay]]",
    "Show Trip / Vehicle overlay": "[[Show Trip / Vehicle overlay]]",
    "Show frame rate overlay": "[[Show frame rate overlay]]",
    "Show volume changes in CarPlay / Android Auto": "[[Show volume changes in CarPlay / Android Auto]]",
    "Sound": "[[Sound]]",
    "Storage: size not known": "[[Storage: size not known]]",
    "Street name": "[[Street name]]",
    "TEL opens Phone app (no phone in iDrive)": "[[TEL opens Phone app (no phone in iDrive)]]",
    "This is free software, non-commercial use only.": "[[This is free software, non-commercial use only.]]",
    "Trip / Vehicle overlay position": "[[Trip / Vehicle overlay position]]",
    "Trip / Vehicle overlay position: Right": "[[Trip / Vehicle overlay position: Right]]",
    "Use the entire display width *": "[[Use the entire display width *]]",
    "Use the head unit's own Wi-Fi": "[[Use the head unit's own Wi-Fi]]",
    "Volume display": "[[Volume display]]",
    "Volume display: BMW": "[[Volume display: BMW]]",
    "Waze arrows from the CarPlay picture": "[[Waze arrows from the CarPlay picture]]",
    "When connected, forward these buttons": "[[When connected, forward these buttons]]",
    "Wireless": "[[Wireless]]",
    "Wireless CarPlay / Android Auto": "[[Wireless CarPlay / Android Auto]]",
    "Yes": "[[Yes]]",
    "empty": "[[empty]]",
    "no version file": "[[no version file]]",
    "to CarPlay / Android Auto:": "[[to CarPlay / Android Auto:]]",
    "© 2026 Valentin Radu. All rights reserved.": "[[© 2026 Valentin Radu. All rights reserved.]]",
    "Slot": "[[Slot]]",
    "Reboot and use slot": "[[Reboot and use slot]]",
    "Reboot head unit and use slot": "[[Reboot head unit and use slot]]",
    "Sessions logged:": "[[Sessions logged:]]",
    "Space used: $1 MB of $2 MB": "[[Space used: $1 MB of $2 MB]]",
    "Storage: $1 MB free of $2 MB": "[[Storage: $1 MB free of $2 MB]]",
    "Connections": "[[Connections]]",
    "Interaction": "[[Interaction]]",
    "System": "[[System]]",
    "Wired (uses USB)": "[[Wired (uses USB)]]",
    "Wireless (uses Bluetooth and Wi-Fi)": "[[Wireless (uses Bluetooth and Wi-Fi)]]",
    "Use CarPlay / Android Auto over USB with:": "[[Use CarPlay / Android Auto over USB with:]]",
    "Manage USB devices": "[[Manage USB devices]]",
    "Forget the following USB devices:": "[[Forget the following USB devices:]]",
    "OK": "[[OK]]",
    "Use CarPlay / Android Auto wirelessly with:": "[[Use CarPlay / Android Auto wirelessly with:]]",
    "Manage Bluetooth devices": "[[Manage Bluetooth devices]]",
    "Bring session to front": "[[Bring session to front]]",
    "Reboot head unit for changes to take effect.": "[[Reboot head unit for changes to take effect.]]",
    "Keep telephone connected": "[[Keep telephone connected]]",
    "Layout": "[[Layout]]",
    "Suggested Appearance": "[[Suggested Appearance]]",
    "Overlay": "[[Overlay]]",
    "Show volume changes": "[[Show volume changes]]",
    "Playback method": "[[Playback method]]",
    "Forward controller buttons when a session is running": "[[Forward controller buttons when a session is running]]",
    "BMW app": "[[BMW app]]",
    "Developer Options": "[[Developer Options]]",
    "Uninstall": "[[Uninstall]]",
    "Uninstall CarPlay / Android Auto support?": "[[Uninstall CarPlay / Android Auto support?]]",
    "Could not queue the uninstall": "[[Could not queue the uninstall]]",
    "Limit supplied power for connected device": "[[Limit supplied power for connected device]]",
    "Show overlay on the left side": "[[Show overlay on the left side]]",
    "Show frame rate": "[[Show frame rate]]",
    "Resume playback when session starts": "[[Resume playback when session starts]]",
    "Always resume playback when displaying the image": "[[Always resume playback when displaying the image]]",
    "Restore audio source when session ends": "[[Restore audio source when session ends]]",
    "Mute audio when announcing navigation": "[[Mute audio when announcing navigation]]",
    "Hold BACK button to open CarPlay / Android Auto": "[[Hold BACK button to open CarPlay / Android Auto]]",
    "Hold steering wheel voice button for Siri / Gemini": "[[Hold steering wheel voice button for Siri / Gemini]]",
    "Use controller touchpad in CarPlay / Android Auto": "[[Use controller touchpad in CarPlay / Android Auto]]",
    "Allow ALAC over Wi-Fi (CarPlay, beta)": "[[Allow ALAC over Wi-Fi (CarPlay, beta)]]",
    "Touchpad moves a cursor (iPhone: after reconnect)": "[[Touchpad moves a cursor (iPhone: after reconnect)]]",
    "Touchpad sensitivity": "[[Touchpad sensitivity]]",
    "Two fingers: move the map while zooming (test)": "[[Two fingers: move the map while zooming (test)]]",
    "Show directions in cluster / HUD": "[[Show directions in cluster / HUD]]",
    "Show speed limit": "[[Show speed limit]]",
    "Offer CarPlay / Android Auto data from vehicle's GPS": "[[Offer CarPlay / Android Auto data from vehicle's GPS]]",
    "Enable web interface on port 8000": "[[Enable web interface on port 8000]]",
    "Hide image": "[[Hide image]]",
    "Phone button shows Favourites first": "[[Phone button shows Favourites first]]",
    "BMW app should": "[[BMW app should]]",
    "Overlay the following info:": "[[Overlay the following info:]]",
    "Keep phone connected": "[[Keep phone connected]]",
    "Android Auto only": "[[Android Auto only]]",
    "Android Auto and CarPlay": "[[Android Auto and CarPlay]]",
    "Only at startup": "[[Only at startup]]",
    "Left-hand": "[[Left-hand]]",
    "Right-hand": "[[Right-hand]]",
    "Left-hand drive": "[[Left-hand drive]]",
    "Right-hand drive": "[[Right-hand drive]]",
    "Always Light": "[[Always Light]]",
    "Always Dark": "[[Always Dark]]",
    "Legacy": "[[Legacy]]",
    "Regular": "[[Regular]]",
    "Disabled": "[[Disabled]]",
    "Full screen": "[[Full screen]]",
    "Split screen": "[[Split screen]]",
    "Trip": "[[Trip]]",
    "Vehicle": "[[Vehicle]]",
    "All": "[[All]]",
    "Trip computer": "[[Trip computer]]",
    "Vehicle information": "[[Vehicle information]]",
    "All of the above": "[[All of the above]]",
    "Send BACK": "[[Send BACK]]",
    "Send MENU": "[[Send MENU]]",
    "Shortcut 8": "[[Shortcut 8]]",
    "Trigger shortcut 8": "[[Trigger shortcut 8]]",
    "Do nothing": "[[Do nothing]]",
    "MEDIA button": "[[MEDIA button]]",
    "MENU button": "[[MENU button]]",
    "Music volume during navigation": "[[Music volume during navigation]]",
    "NAV button": "[[NAV button]]",
    "TEL button": "[[TEL button]]",
    "Controller long press": "[[Controller long press]]",
    "Opens current music app": "[[Opens current music app]]",
    "Opens the phone's dialer app": "[[Opens the phone's dialer app]]",
    "Opens current navigation app": "[[Opens current navigation app]]",
    "Opens home screen in CarPlay / Android Auto": "[[Opens home screen in CarPlay / Android Auto]]",
    "Session is never brought to front after starting": "[[Session is never brought to front after starting]]",
    "Bring session to front only at iDrive startup": "[[Bring session to front only at iDrive startup]]",
    "Brings session to front as it starts at all times": "[[Brings session to front as it starts at all times]]",
    "Adjusts image based on steering wheel positioning": "[[Adjusts image based on steering wheel positioning]]",
    "Driver sits on the left": "[[Driver sits on the left]]",
    "Driver sits on the right": "[[Driver sits on the right]]",
    "Suggests dark mode when the headlights are on": "[[Suggests dark mode when the headlights are on]]",
    "Suggests light mode at all times": "[[Suggests light mode at all times]]",
    "Suggests dark mode at all times": "[[Suggests dark mode at all times]]",
    "Override Online Entertainment (F3)": "[[Override Online Entertainment (F3)]]",
    "Override Rear-seat Entertainment (F6)": "[[Override Rear-seat Entertainment (F6)]]",
    "Displays a BMW-like overlay over the image": "[[Displays a BMW-like overlay over the image]]",
    "Displays a compact overlay at the top of the image": "[[Displays a compact overlay at the top of the image]]",
    "Does not show any overlay on the image": "[[Does not show any overlay on the image]]",
    "1280x480, session's image covers entire display": "[[1280x480, session's image covers entire display]]",
    "800x480, iDrive split screen fits on the right": "[[800x480, iDrive split screen fits on the right]]",
    "Session's image leaves the rounded edges free": "[[Session's image leaves the rounded edges free]]",
    "Maintains connection only for Android Auto": "[[Maintains connection only for Android Auto]]",
    "Maintains connection for CarPlay and Android Auto": "[[Maintains connection for CarPlay and Android Auto]]",
    "Shows start time, duration, distance, average consumption and average speed": "[[Shows start time, duration, distance, average consumption and average speed]]",
    "Shows range, fuel level, consumption, temperatures and battery voltage": "[[Shows range, fuel level, consumption, temperatures and battery voltage]]",
    "Shows all data above in a larger box": "[[Shows all data above in a larger box]]",
    "Do not overlay any information over the stream": "[[Do not overlay any information over the stream]]",
    "Go back to the previous screen in iDrive": "[[Go back to the previous screen in iDrive]]",
    "Opens iDrive's main menu": "[[Opens iDrive's main menu]]",
    "Press button 8 on the user programmable row": "[[Press button 8 on the user programmable row]]",
    "The session will remain on screen": "[[The session will remain on screen]]"
};
const Menu_Caption = (s) => Menu_Captions[s] ?? s;
function Menu_Live(s) {
    return Menu_Caption(s)
        .replace(/^Slot ([AB]): (.*?)( \(in use(?:, srm)?\)| \(broken\))?$/, (_, slot, version, status) =>
            "[[Slot]] " + slot + ": " + Menu_Caption(version) + Menu_Caption(status || ""))
        .replace(/^Reboot and use slot ([AB])$/, "[[Reboot and use slot]] $1")
        .replace(/^Reboot head unit and use slot ([AB])\?$/, "[[Reboot head unit and use slot]] $1?")
        .replace(/^Sessions logged: (\d+)$/, "[[Sessions logged:]] $1")
        .replace(/^Space used: ([\d.]+) MB of (\d+) MB$/, "[[Space used: $1 MB of $2 MB]]")
        .replace(/^Storage: (\d+) MB free of (\d+) MB$/, "[[Storage: $1 MB free of $2 MB]]");
}

function Menu_Text(row) {
    const own = menu_values.texts[row.getAttribute("model")];
    return own !== undefined ? Menu_Live(own) : Menu_Live(row.getAttribute("text") || "");
}
// A list of the XML, its rows from menu.hpp: a row with its value at the right that opens a page ("opens"), or rows with a
// tick each (one of them: "one"; then what the row does under its name, if it has that), whose click sends the list's
// action with the row
function Menu_List(row) {
    const list = (menu_values.lists || {})[row.getAttribute("id")], id = "menu" + row.getAttribute("id") + "_";
    if (!list) return [];
    return list.rows.map((r, i) => {
        if (list.opens) {
            const b = document.createElement("button"), value = document.createElement("span");
            b.type = "button";
            b.id = id + i;
            b.className = "list-group-item list-group-item-action d-flex justify-content-between align-items-center";
            value.className = "badge text-bg-secondary ms-auto me-2";
            value.textContent = Menu_Caption(r[1]);
            b.append(Menu_Caption(r[0]), value);
            b.insertAdjacentHTML("beforeend", '<i class="fa-solid fa-chevron-right text-secondary"></i>');
            b.addEventListener("click", () => Menu_Open(String(list.opens)));
            return b;
        }
        const item = document.createElement("div"), box = document.createElement("div"), label = document.createElement("label"), input = document.createElement("input");
        item.className = "list-group-item";
        box.className = "form-check mb-0";
        input.type = list.one ? "radio" : "checkbox";
        if (list.one) input.name = id;
        input.id = label.htmlFor = id + i;
        input.className = "form-check-input";
        input.checked = r[0] == 1;
        label.className = "form-check-label w-100";
        label.textContent = list.one || row.getAttribute("id") === "4170" ? Menu_Caption(r[1]) : r[1];
        if (r[2]) {
            const about = document.createElement("div");
            about.className = "small text-secondary";
            about.textContent = Menu_Caption(r[2]);
            label.append(about);
        }
        input.addEventListener("change", () => Menu_Send(list.action, i));
        box.append(input, label);
        item.append(box);
        return item;
    });
}
async function Menu_Send(action, value, live) {
    const error = document.getElementById("menuError");
    let d = { ok: false, message: "[[No connection to the car.]]" };
    try {
        const r = await fetch(window.location.origin + "/menu", { method: "POST", body: new URLSearchParams({ action: action, value: value, live: live ? 1 : 0 }) });
        d = r.ok ? await r.json() : { ok: false, message: r.status + " " + r.statusText };
    } catch (e) { }
    if (live) return d;
    error.classList.toggle("d-none", d.ok);
    error.textContent = d.message;
    menu_drawn = "";
    await Menu_Load();
    return d;
}
function Menu_Row(row) {
    const kind = row.tagName, action = row.getAttribute("action"), value = Menu_Value(row), text = Menu_Text(row), id = "menu" + row.getAttribute("id");
    const hidden = [...row.querySelectorAll("property")].some((p) => p.getAttribute("id") == "3" && p.getAttribute("value") == "false");
    if (kind == "list") return Menu_List(row);
    if (kind == "label") {
        if (!text || (hidden && menu_values.texts[row.getAttribute("model")] === undefined)) return null;
        const div = document.createElement("div");
        div.className = "list-group-item text-secondary";
        div.textContent = text;
        return div;
    }
    const does = menu_values.buttons[action], target = kind == "button" && !does ? Menu_Target(action) : null;
    const off = menu_values.greyed.includes(Number(row.getAttribute("id"))) || (kind == "button" ? !does && !target : value === undefined);
    if (kind == "button") {
        const b = document.createElement("button");
        b.type = "button";
        b.className = "list-group-item list-group-item-action d-flex justify-content-between align-items-center";
        b.disabled = off;
        b.append(text);
        if (target) b.insertAdjacentHTML("beforeend", '<i class="fa-solid fa-chevron-right text-secondary"></i>');
        b.addEventListener("click", async () => {
            if (target) { Menu_Open(target.id || target.getAttribute("id")); return; }
            if (does == "back") { Menu_Back(); return; }
            if (Menu_Ask[action] && !(await Ui_Confirm(Menu_Ask[action]))) return;
            b.disabled = true;
            const d = await Menu_Send(action, 1);
            if (does == "reboot" || does == "slot" || does == "uninstall") Ui_Alert((d.ok ? "[[The system is now rebooting. Refresh the page after approximately 1 minute.]]" : "[[The head unit could not be rebooted.]]") + "\n\n" + (d.message || ""));
            else if (d.ok) Menu_Back();
        });
        return b;
    }
    const item = document.createElement("div"), label = document.createElement("label"), input = document.createElement("input");
    item.className = "list-group-item";
    input.id = label.htmlFor = id;
    input.disabled = off;
    if (kind == "gauge") {
        const m = menu_xml.querySelector('raGaugeModel[id="' + row.getAttribute("model") + '"]'), about = menu_values.gauges[action] || ["?", ""];
        const show = () => { label.textContent = Menu_Caption(about[0]) + (off ? "" : ": " + (Number(m.getAttribute("min")) < 0 && input.value > 0 ? "+" : "") + input.value + Menu_Caption(about[1])); };
        input.type = "range";
        input.className = "form-range";
        input.min = m.getAttribute("min");
        input.max = m.getAttribute("max");
        input.step = m.getAttribute("increment");
        input.value = off ? m.getAttribute("value") : value;
        let sent = Promise.resolve(), next;
        input.addEventListener("input", () => {              // heard at once; one request after the other, the last value always
            menu_moving = true;
            show();
            if (next === undefined && row.getAttribute("changeAction")) sent = sent.then(() => { const v = next; next = undefined; return Menu_Send(action, v, true); });
            next = input.value;
        });
        input.addEventListener("change", async () => { await sent; menu_moving = false; Menu_Send(action, input.value); });
        show();
        item.append(label, input);
    } else if (kind == "checkbox" || kind == "radiobutton") {
        const box = document.createElement("div");
        box.className = "form-check mb-0";
        input.type = kind == "checkbox" ? "checkbox" : "radio";
        input.name = kind == "checkbox" ? id : "menuChoice";
        input.className = "form-check-input";
        input.checked = value == 1;
        label.className = "form-check-label w-100";
        label.textContent = text;
        input.addEventListener("change", async () => {
            if (!input.checked && Menu_Ask[action] && !(await Ui_Confirm(Menu_Ask[action]))) { input.checked = true; return; }
            Menu_Send(action, input.checked ? 1 : 0);
        });
        box.append(input, label);
        item.append(box);
    } else return null;                                      // a kind of control this page has not seen yet
    return item;
}
function Menu_Draw() {
    const now = menu_page + JSON.stringify(menu_values), state = Menu_State(menu_page);
    if (now == menu_drawn || menu_moving) return;            // the same: the row under the mouse stays
    menu_drawn = now;
    const focus = document.activeElement && document.activeElement.id;
    document.getElementById("menuTitle").textContent = Menu_Caption(state.getAttribute("text"));
    document.getElementById("menuBack").disabled = menu_page == Menu_Root;
    document.getElementById("menuList").replaceChildren(...Menu_Rows(state).flatMap(Menu_Row).filter((r) => r));
    if (focus && focus.startsWith("menu") && document.getElementById(focus)) document.getElementById(focus).focus();
}
function Menu_Open(id) { menu_page = id; Menu_Draw(); }
function Menu_Back() {
    const parent = Menu_State(menu_page).getAttribute("parentId");
    if (menu_page != Menu_Root && Menu_State(parent)) Menu_Open(parent);
}
async function Menu_Load() {
    const error = document.getElementById("menuError");
    try {
        if (!menu_xml) {
            const x = await fetch(window.location.origin + "/menu.xml", { cache: "no-store" });
            if (!x.ok) throw "[[The menu of the installed version was not found.]]";
            const xml = new DOMParser().parseFromString(await x.text(), "text/xml");
            if (xml.querySelector("parsererror")) throw "[[The menu of the installed version was not found.]]";
            menu_xml = xml;
            menu_page = Menu_Root;
        }
        const r = await fetch(window.location.origin + "/menu", { cache: "no-store" });
        if (!r.ok) throw r.status + " " + r.statusText;
        menu_values = await r.json();
        Menu_Draw();
    } catch (e) {
        error.textContent = typeof e == "string" ? e : "[[No connection to the car.]]";
        error.classList.remove("d-none");
    }
}
async function Menu_Follow() {                               // what is changed in iDrive meanwhile; only while this tab is in front
    clearTimeout(menu_timer);
    if (!menu_active || document.hidden) return;
    if (!menu_moving) await Menu_Load();
    clearTimeout(menu_timer);
    menu_timer = setTimeout(Menu_Follow, 2000);
}
function Menu_Display(e) {
    displayDefault(e);
    menu_active = true;
    document.getElementById("menuError").classList.add("d-none");
    Menu_Follow();
    if (e) updateUrl(e);
}
document.getElementById("menuBack").addEventListener("click", Menu_Back);
document.addEventListener("visibilitychange", Menu_Follow);
cbDisplayDefault.push(() => { menu_active = false; });
