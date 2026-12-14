import React from "react";
import { useLocalSearchParams, useRouter } from "expo-router";
import { SafeAreaView } from "react-native-safe-area-context";
import { colors } from "@dubai-io/design-tokens";
import { ApprovalScreen } from "../src/features/tasks/ApprovalScreen";

export default function ApprovalRoute() {
  const router = useRouter();
  const { actionId } = useLocalSearchParams<{ actionId?: string }>();
  return (
    <SafeAreaView edges={["top"]} style={{ flex: 1, backgroundColor: colors.canvas }}>
      <ApprovalScreen
        actionId={typeof actionId === "string" ? actionId : ""}
        onOpenTask={(taskId) => router.push(`/task?taskId=${encodeURIComponent(taskId)}`)}
        onOpenSettings={() => router.push("/connect")}
      />
    </SafeAreaView>
  );
}
