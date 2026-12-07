// Reads GET /v1/floor and sets each office light by the contract's light rule (AWK-17).

#include "WurkitLiveFeedSubsystem.h"

#include "Components/LightComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/GameInstance.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "HttpModule.h"
#include "Interfaces/IHttpResponse.h"
#include "HAL/PlatformProcess.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"

DEFINE_LOG_CATEGORY_STATIC(LogWurkitLiveFeed, Log, All);

namespace
{
	const TCHAR* DefaultServiceUrl = TEXT("http://127.0.0.1:3000");
	const FString LightPrefix = TEXT("light_");

	/** The contract name an actor answers to: a tag first (works in packaged builds), then its label. */
	FString LightNameOf(const AActor* Actor)
	{
		for (const FName& Tag : Actor->Tags)
		{
			const FString TagText = Tag.ToString();
			if (TagText.StartsWith(LightPrefix))
			{
				return TagText;
			}
		}
#if WITH_EDITOR
		const FString Label = Actor->GetActorLabel();
		if (Label.StartsWith(LightPrefix))
		{
			return Label;
		}
#endif
		const FString Name = Actor->GetName();
		return Name.StartsWith(LightPrefix) ? Name : FString();
	}
} // namespace

void UWurkitLiveFeedSubsystem::Initialize(FSubsystemCollectionBase& Collection)
{
	Super::Initialize(Collection);

	if (!FParse::Value(FCommandLine::Get(), TEXT("WurkitService="), ServiceUrl) || ServiceUrl.IsEmpty())
	{
		ServiceUrl = FPlatformMisc::GetEnvironmentVariable(TEXT("WURKIT_OFFICE_URL"));
	}
	if (ServiceUrl.IsEmpty())
	{
		ServiceUrl = DefaultServiceUrl;
	}
	ServiceUrl.RemoveFromEnd(TEXT("/"));

	// The hosted office (Supabase) needs this machine's key, the same one the office watcher uses. It is read
	// from the machine, never shipped in the build: WURKIT_OFFICE_KEY, else -WurkitKeyFile=<path>, else
	// ~/.office-watcher/key. The local service needs no key, so a missing file is fine there.
	OfficeKey = FPlatformMisc::GetEnvironmentVariable(TEXT("WURKIT_OFFICE_KEY")).TrimStartAndEnd();
	if (OfficeKey.IsEmpty())
	{
		FString KeyFile;
		if (!FParse::Value(FCommandLine::Get(), TEXT("WurkitKeyFile="), KeyFile) || KeyFile.IsEmpty())
		{
			KeyFile = FPaths::Combine(FPlatformProcess::UserHomeDir(), TEXT(".office-watcher"), TEXT("key"));
		}
		if (FFileHelper::LoadFileToString(OfficeKey, *KeyFile))
		{
			OfficeKey.TrimStartAndEndInline();
		}
	}

	SinceLastPoll = PollSeconds;   // read straight away
	TickHandle = FTSTicker::GetCoreTicker().AddTicker(
		FTickerDelegate::CreateUObject(this, &UWurkitLiveFeedSubsystem::Tick), 0.0f);
	UE_LOG(LogWurkitLiveFeed, Log, TEXT("Live feed reading %s/v1/floor every %.1f s (%s)"), *ServiceUrl, PollSeconds,
		OfficeKey.IsEmpty() ? TEXT("no office key") : TEXT("with this machine's office key"));
}

void UWurkitLiveFeedSubsystem::Deinitialize()
{
	FTSTicker::GetCoreTicker().RemoveTicker(TickHandle);
	Lights.Reset();
	BaseIntensity.Reset();
	Super::Deinitialize();
}

bool UWurkitLiveFeedSubsystem::Tick(float DeltaSeconds)
{
	SinceLastPoll += DeltaSeconds;
	if (!bInFlight && SinceLastPoll >= PollSeconds)
	{
		SinceLastPoll = 0.0f;
		Poll();
	}
	return true;
}

void UWurkitLiveFeedSubsystem::Poll()
{
	const TSharedRef<IHttpRequest, ESPMode::ThreadSafe> Request = FHttpModule::Get().CreateRequest();
	Request->SetURL(ServiceUrl + TEXT("/v1/floor"));
	Request->SetVerb(TEXT("GET"));
	Request->SetHeader(TEXT("Accept"), TEXT("application/json"));
	if (!OfficeKey.IsEmpty())
	{
		Request->SetHeader(TEXT("x-office-key"), OfficeKey);
	}
	Request->SetTimeout(5.0f);
	Request->OnProcessRequestComplete().BindUObject(this, &UWurkitLiveFeedSubsystem::OnPollDone);
	bInFlight = Request->ProcessRequest();
	if (!bInFlight)
	{
		SetConnected(false, TEXT("the request couldn't start"));
	}
}

void UWurkitLiveFeedSubsystem::OnPollDone(FHttpRequestPtr Request, FHttpResponsePtr Response, bool bOk)
{
	bInFlight = false;
	if (!bOk || !Response.IsValid())
	{
		SetConnected(false, TEXT("no answer"));
		return;
	}
	if (Response->GetResponseCode() != 200)
	{
		SetConnected(false, FString::Printf(TEXT("HTTP %d"), Response->GetResponseCode()));
		return;
	}
	if (!ApplyFloorJson(Response->GetContentAsString()))
	{
		SetConnected(false, TEXT("the floor payload didn't parse"));
		return;
	}
	SetConnected(true, FString());
}

void UWurkitLiveFeedSubsystem::SetConnected(bool bNow, const FString& Why)
{
	if (bNow)
	{
		if (!bConnected)
		{
			UE_LOG(LogWurkitLiveFeed, Log, TEXT("Office Service connected at %s"), *ServiceUrl);
		}
		bConnected = true;
		Reported.Remove(TEXT("service"));
		return;
	}
	bConnected = false;
	// Loud once per outage, never silent. Lights keep their last state until the service is back.
	ReportOnce(TEXT("service"), FString::Printf(
		TEXT("Can't read the Office Service at %s/v1/floor (%s). Office lights are frozen until it answers."), *ServiceUrl, *Why));
}

bool UWurkitLiveFeedSubsystem::ApplyFloorJson(const FString& Json)
{
	TSharedPtr<FJsonObject> Root;
	const TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Json);
	if (!FJsonSerializer::Deserialize(Reader, Root) || !Root.IsValid())
	{
		return false;
	}

	// GET /v1/floor gives { floors: [...] }; GET /v1/floor?floor=N gives one floor.
	TArray<TSharedPtr<FJsonObject>> Floors;
	const TArray<TSharedPtr<FJsonValue>>* FloorValues = nullptr;
	if (Root->TryGetArrayField(TEXT("floors"), FloorValues))
	{
		for (const TSharedPtr<FJsonValue>& Value : *FloorValues)
		{
			const TSharedPtr<FJsonObject>* FloorObject = nullptr;
			if (Value.IsValid() && Value->TryGetObject(FloorObject))
			{
				Floors.Add(*FloorObject);
			}
		}
	}
	else
	{
		Floors.Add(Root);
	}

	if (Lights.Num() == 0 || LightsWorld.Get() != (GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr))
	{
		CacheLights();
	}

	int32 Count = 0;
	for (const TSharedPtr<FJsonObject>& Floor : Floors)
	{
		const TArray<TSharedPtr<FJsonValue>>* Offices = nullptr;
		if (!Floor.IsValid() || !Floor->TryGetArrayField(TEXT("offices"), Offices))
		{
			return false;
		}
		for (const TSharedPtr<FJsonValue>& Value : *Offices)
		{
			const TSharedPtr<FJsonObject>* Office = nullptr;
			FString AgentId, Status;
			bool bLit = false;
			if (!Value.IsValid() || !Value->TryGetObject(Office)
				|| !(*Office)->TryGetStringField(TEXT("agent_id"), AgentId)
				|| !(*Office)->TryGetStringField(TEXT("status"), Status)
				|| !(*Office)->TryGetBoolField(TEXT("lit"), bLit))
			{
				return false;
			}
			ApplyOffice(AgentId, Status, bLit);
			++Count;
		}
	}

	OnFloorJson.Broadcast(Json);
	ForwardToMinimap(Json);
	return Count > 0 || Floors.Num() > 0;
}

void UWurkitLiveFeedSubsystem::CacheLights()
{
	Lights.Reset();
	UWorld* World = GetGameInstance() ? GetGameInstance()->GetWorld() : nullptr;
	LightsWorld = World;
	if (World == nullptr)
	{
		return;
	}
	for (TActorIterator<AActor> It(World); It; ++It)
	{
		const FString Name = LightNameOf(*It);
		if (Name.IsEmpty())
		{
			continue;
		}
		TInlineComponentArray<ULightComponent*> Components(*It);
		for (ULightComponent* Light : Components)
		{
			if (Light == nullptr)
			{
				continue;
			}
			if (Light->Mobility != EComponentMobility::Movable)
			{
				ReportOnce(Name + TEXT(":mobility"), FString::Printf(
					TEXT("%s isn't Movable, so it can't change at runtime. Run unreal/Scripts/tag_contract_actors.py in the editor."), *Name));
			}
			BaseIntensity.FindOrAdd(Light, Light->Intensity);
			Lights.FindOrAdd(Name.RightChop(LightPrefix.Len())).Add(Light);
		}
	}
	Applied.Reset();
	UE_LOG(LogWurkitLiveFeed, Log, TEXT("Found lights for %d offices"), Lights.Num());
}

void UWurkitLiveFeedSubsystem::ApplyOffice(const FString& AgentId, const FString& Status, bool bLit)
{
	const TArray<TWeakObjectPtr<ULightComponent>>* OfficeLights = Lights.Find(AgentId);
	if (OfficeLights == nullptr || OfficeLights->Num() == 0)
	{
		ReportOnce(TEXT("missing:") + AgentId, FString::Printf(
			TEXT("The feed lists %s, but the level has no light_%s actor, so that office can't light up."), *AgentId, *AgentId));
		return;
	}

	const FWurkitOfficeLightLevel Level = WurkitOfficeLighting::ForState(Status, bLit);
	if (const FWurkitOfficeLightLevel* Was = Applied.Find(AgentId); Was && *Was == Level)
	{
		return;
	}
	Applied.Add(AgentId, Level);

	for (const TWeakObjectPtr<ULightComponent>& Weak : *OfficeLights)
	{
		ULightComponent* Light = Weak.Get();
		if (Light == nullptr)
		{
			continue;
		}
		const float* Base = BaseIntensity.Find(Weak);
		Light->SetUseTemperature(true);
		Light->SetTemperature(Level.Kelvin);
		Light->SetIntensity((Base ? *Base : Light->Intensity) * Level.Brightness);
		Light->SetVisibility(Level.Brightness > 0.0f);
	}
	UE_LOG(LogWurkitLiveFeed, Verbose, TEXT("%s: %s, lit %d, brightness %.2f"), *AgentId, *Status, bLit ? 1 : 0, Level.Brightness);
}

void UWurkitLiveFeedSubsystem::ForwardToMinimap(const FString& Json)
{
	// Max's minimap is its own plugin; reach it by name so neither plugin needs the other to build.
	static const TCHAR* MinimapClassPath = TEXT("/Script/WurkitMinimap.WurkitMinimapSubsystem");
	UClass* MinimapClass = FindObject<UClass>(nullptr, MinimapClassPath);
	UGameInstance* GameInstance = GetGameInstance();
	if (MinimapClass == nullptr || GameInstance == nullptr || !MinimapClass->IsChildOf(UGameInstanceSubsystem::StaticClass()))
	{
		return;
	}
	UGameInstanceSubsystem* Minimap = GameInstance->GetSubsystemBase(MinimapClass);
	UFunction* Apply = Minimap ? Minimap->FindFunction(TEXT("ApplyFloorCollectionJson")) : nullptr;
	if (Apply == nullptr)
	{
		return;
	}
	struct FApplyParams
	{
		FString Json;
		bool ReturnValue = false;
	} Params{Json};
	Minimap->ProcessEvent(Apply, &Params);
}

void UWurkitLiveFeedSubsystem::ReportOnce(const FString& Key, const FString& ProblemText)
{
	if (Reported.Contains(Key))
	{
		return;
	}
	Reported.Add(Key);
	UE_LOG(LogWurkitLiveFeed, Warning, TEXT("%s"), *ProblemText);
	OnProblem.Broadcast(ProblemText);
}
