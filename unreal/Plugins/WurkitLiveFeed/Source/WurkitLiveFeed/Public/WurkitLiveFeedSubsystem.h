// Polls the Office Service and lights each office from its live state (AWK-17).
//
// Why polling: GET /v1/stream announces heartbeats at once, but an office going dark is only a
// heartbeat ageing past 5 minutes, which sends no event. Reading GET /v1/floor every couple of
// seconds catches both, from one local service, at no real cost.
//
// Service address: -WurkitService=http://host:port on the command line, else the
// WURKIT_OFFICE_URL environment variable, else http://127.0.0.1:3000 (the service default).
#pragma once

#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Interfaces/IHttpRequest.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "WurkitOfficeLighting.h"
#include "WurkitLiveFeedSubsystem.generated.h"

class ULightComponent;

/** Fired with plain-English text when the service can't be read or the level is missing a light. */
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWurkitLiveFeedProblem, const FString&, ProblemText);

/** Fired with the raw GET /v1/floor body after every good read, for anything else that wants it. */
DECLARE_DYNAMIC_MULTICAST_DELEGATE_OneParam(FWurkitLiveFeedFloorJson, const FString&, Json);

UCLASS()
class WURKITLIVEFEED_API UWurkitLiveFeedSubsystem : public UGameInstanceSubsystem
{
	GENERATED_BODY()

public:
	virtual void Initialize(FSubsystemCollectionBase& Collection) override;
	virtual void Deinitialize() override;

	/** Seconds between reads of GET /v1/floor. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Wurkit Live Feed")
	float PollSeconds = 2.0f;

	UFUNCTION(BlueprintPure, Category = "Wurkit Live Feed")
	FString GetServiceUrl() const { return ServiceUrl; }

	/** True once the service answered and the last read was good. */
	UFUNCTION(BlueprintPure, Category = "Wurkit Live Feed")
	bool IsConnected() const { return bConnected; }

	/** Applies one GET /v1/floor body by hand (a fixture, or a test). False if it doesn't parse. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Live Feed")
	bool ApplyFloorJson(const FString& Json);

	/** Forget the cached lights, for example after streaming another floor in. */
	UFUNCTION(BlueprintCallable, Category = "Wurkit Live Feed")
	void RefreshLights() { Lights.Reset(); }

	UPROPERTY(BlueprintAssignable, Category = "Wurkit Live Feed")
	FWurkitLiveFeedProblem OnProblem;

	UPROPERTY(BlueprintAssignable, Category = "Wurkit Live Feed")
	FWurkitLiveFeedFloorJson OnFloorJson;

private:

	bool Tick(float DeltaSeconds);
	void Poll();
	void OnPollDone(FHttpRequestPtr Request, FHttpResponsePtr Response, bool bOk);
	void SetConnected(bool bNow, const FString& Why);

	void CacheLights();
	void ApplyOffice(const FString& AgentId, const FString& Status, bool bLit);
	void ForwardToMinimap(const FString& Json);
	void ReportOnce(const FString& Key, const FString& ProblemText);

	FString ServiceUrl;
	/** The machine key for the hosted office (sent as x-office-key); empty for the local service. Never logged. */
	FString OfficeKey;
	FTSTicker::FDelegateHandle TickHandle;
	float SinceLastPoll = 0.0f;
	bool bInFlight = false;
	bool bConnected = false;

	/** agent_id to the lights in that office (actors tagged or labelled light_<agent_id>). */
	TMap<FString, TArray<TWeakObjectPtr<ULightComponent>>> Lights;
	/** Each light's intensity as built in the editor, so dimming is always relative to it. */
	TMap<TWeakObjectPtr<ULightComponent>, float> BaseIntensity;
	TWeakObjectPtr<UWorld> LightsWorld;
	TMap<FString, FWurkitOfficeLightLevel> Applied;
	TSet<FString> Reported;
};
