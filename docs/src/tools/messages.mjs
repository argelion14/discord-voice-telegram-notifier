export function preview(template, { user, guild, event, from, to, time }) {
  const from_channel = event === "join" ? "" : from;
  const to_channel = event === "leave" ? "" : to;
  const vars = {
    user,
    guild,
    from_channel,
    to_channel,
    channel: to_channel || from_channel,
    time,
  };
  const slot = /\{(user|guild|channel|from_channel|to_channel|time)\}/g;
  const text = template.trim();
  if (!text || [...text].length > 2000 || /[{}]/.test(text.replace(slot, "")))
    return null;
  return [...text.replace(slot, (_, k) => vars[k])].slice(0, 4096).join("");
}
export function templates(event, es) {
  const action = es
    ? {
        join: "entró en {channel}",
        leave: "salió de {channel}",
        move: "pasó de {from_channel} a {to_channel}",
      }
    : {
        join: "joined {channel}",
        leave: "left {channel}",
        move: "moved from {from_channel} to {to_channel}",
      };
  const emoji = { join: "🟢", leave: "🔴", move: "🔀" }[event];
  const summary = "{user} " + action[event];
  return [
    emoji + " " + summary + " · {guild} · {time}",
    summary,
    "🎮 {guild} | " + summary + " ⚡",
    "[{time}] {guild} — " + summary + ".",
    summary + " · {guild} · {time}",
    emoji + " " + summary + "\n🏠 {guild}\n🕒 {time}",
  ];
}
export function allowed({ event, user, guild, from, to }, settings) {
  const rooms = event === "move" ? [from, to] : [event === "join" ? to : from];
  return (
    settings[event] &&
    settings.ignored !== user &&
    (!settings.guild || settings.guild === guild) &&
    (!settings.room || rooms.includes(settings.room)) &&
    !rooms.includes(settings.excluded)
  );
}
