-- Runs in a Roblox place, started by deploy.py, which puts these in front:
--   PACKAGE  the name of the package
--   BUILD    what was built, for people who look at the object in the place
--   MODEL    the .rbxm file as Base64
-- It replaces that one object in ServerScriptService, then saves and publishes the place.
-- Returns "saved", or "stale" when another package saved the place meanwhile.

local AssetService = game:GetService("AssetService")
local EncodingService = game:GetService("EncodingService")
local LogService = game:GetService("LogService")
local MemoryStoreService = game:GetService("MemoryStoreService")
local SerializationService = game:GetService("SerializationService")
local ServerScriptService = game:GetService("ServerScriptService")
local StarterPlayer = game:GetService("StarterPlayer")

local CLAIM_SECONDS = 600 -- longer than a task can run

local objects = SerializationService:DeserializeInstancesAsync(EncodingService:Base64Decode(buffer.fromstring(MODEL)))
local package = objects[1]
assert(#objects == 1 and package.Name == PACKAGE, `the file must hold one object named {PACKAGE}`)
local old = ServerScriptService:FindFirstChild(PACKAGE)
assert(
	old == nil or old.ClassName == package.ClassName,
	`ServerScriptService.{PACKAGE} is not this package, so it stays. Rename or remove it first`
)

-- This task has a copy of the place. When another one saved since, saving this copy would undo that. So only one
-- task may save each version of a place.
local claims = MemoryStoreService:GetHashMap("PackageDeploys")
local place = tostring(game.PlaceId)
local version = game.PlaceVersion
local reached, claim = pcall(function()
	return claims:UpdateAsync(place, function(saved)
		return if saved and saved >= version then nil else version
	end, CLAIM_SECONDS)
end)
if not reached then
	print(`Could not check for other packages: {claim}`)
elseif claim == nil and version > 0 then
	return "stale"
end

if old then
	old:Destroy()
end
package:SetAttribute("Build", BUILD)
package.Parent = ServerScriptService

-- Every task adds the player scripts of Roblox to its copy of the place, also when they are there already. Saved each
-- time, they grew one place past the 8 MB that a script can save. So of each only the first one stays, and none
-- directly in StarterPlayer: nothing reads them there, and a game keeps its own PlayerModule in StarterPlayerScripts.
local function removeCopies(parent, name, kept)
	for _, child in if parent then parent:GetChildren() else {} do
		if child.Name == name and child:IsA("LuaSourceContainer") then
			if kept > 0 then
				kept -= 1
			else
				child:Destroy()
			end
		end
	end
end
local playerScripts = StarterPlayer:FindFirstChildOfClass("StarterPlayerScripts")
removeCopies(StarterPlayer, "PlayerModule", 0)
removeCopies(playerScripts, "RbxCharacterSounds", 1)
removeCopies(playerScripts and playerScripts:FindFirstChild("RbxCharacterSounds"), "AtomicBinding", 1)

-- The objects that are in one parent most often, which shows what makes a place too big.
local function mostRepeated()
	local counts = {}
	for _, object in game:GetDescendants() do
		local reached, name = pcall(function()
			return `{object.Parent:GetFullName()}.{object.Name}`
		end)
		if reached then
			counts[name] = (counts[name] or 0) + 1
		end
	end
	local names = {}
	for name in counts do
		table.insert(names, name)
	end
	table.sort(names, function(a, b)
		return counts[a] > counts[b]
	end)
	local lines = {}
	for index = 1, math.min(5, #names) do
		table.insert(lines, `{counts[names[index]]} x {names[index]}`)
	end
	return table.concat(lines, ", ")
end

-- A failed save can show up as an error in the log only.
local problems = {}
LogService.MessageOut:Connect(function(message, kind)
	if kind == Enum.MessageType.MessageError then
		table.insert(problems, message)
	end
end)
local saved, reason = pcall(function()
	AssetService:SavePlaceAsync()
end)
task.wait(1)
if not saved then
	table.insert(problems, tostring(reason))
end
if #problems > 0 then
	pcall(function()
		claims:RemoveAsync(place)
	end)
	error(`{table.concat(problems, " | ")} Most repeated: {mostRepeated()}`, 0)
end
return "saved"
