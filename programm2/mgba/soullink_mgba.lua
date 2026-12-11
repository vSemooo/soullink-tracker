-- SoulLink-Tracker: Brücke für mGBA (ab 0.10)
-- In mGBA: Werkzeuge → Skripting … → Datei → Skript laden … → diese Datei wählen.
-- Das Skript öffnet einen kleinen Server nur auf diesem PC (127.0.0.1, Port 45990–45999).
-- Der Tracker fragt darüber Speicherbereiche ab; das Skript verändert nichts am Spiel.
--
-- Anfrage: 8 Bytes = Adresse (u32, little endian) + Länge (u32)
-- Antwort: genau <Länge> Bytes. Adresse 0xFFFFFFFF liefert den Spielcode (4 Zeichen) + 4 Null-Bytes.

local server, port = nil, nil
local clients = {}
local MAXLEN = 0x40000

local function u32(s, i)
  local a, b, c, d = s:byte(i, i + 3)
  return a + b * 0x100 + c * 0x10000 + d * 0x1000000
end

local function handle(id)
  local c = clients[id]
  if not c then return end
  while true do
    local data, err = c.sock:receive(4096)
    if data then
      c.buf = c.buf .. data
    else
      if err ~= socket.ERRORS.AGAIN then
        c.sock:close()
        clients[id] = nil
        return
      end
      break
    end
  end
  while #c.buf >= 8 do
    local addr, len = u32(c.buf, 1), u32(c.buf, 5)
    c.buf = c.buf:sub(9)
    local out
    if addr == 0xFFFFFFFF then
      local code = "????"
      if emu then code = (emu:getGameCode() or "????"):gsub("^AGB%-", "") end
      out = (code .. "    "):sub(1, 4) .. string.rep("\0", 4)
    elseif len > 0 and len <= MAXLEN and emu then
      out = emu:readRange(addr, len)
    else
      out = string.rep("\0", math.min(len, MAXLEN))
    end
    c.sock:send(out)
  end
end

local function accept()
  local sock, err = server:accept()
  if not sock then return end
  local id = tostring(sock)
  clients[id] = { sock = sock, buf = "" }
  sock:add("received", function() handle(id) end)
  sock:add("error", function()
    if clients[id] then clients[id].sock:close(); clients[id] = nil end
  end)
end

for p = 45990, 45999 do
  local s = socket.bind("127.0.0.1", p)
  if s then
    local ok = s:listen()
    if ok then
      server, port = s, p
      break
    end
    s:close()
  end
end

if server then
  server:add("received", accept)
  console:log("SoulLink-Brücke läuft auf Port " .. port .. ". Fenster darf offen bleiben – Tracker jetzt starten.")
else
  console:error("SoulLink-Brücke: kein freier Port zwischen 45990 und 45999 gefunden.")
end
