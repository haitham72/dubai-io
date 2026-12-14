import React from "react";
import { useLocalSearchParams, useRouter } from "expo-router";
import { SafeAreaView } from "react-native-safe-area-context";
import { colors } from "@dubai-io/design-tokens";
import { TaskThreadScreen } from "../src/features/tasks/TaskThreadScreen";

export default function TaskRoute() {
  const router = useRouter();
  const { taskId } = useLocalSearchParams<{ taskId?: string }>();
  return (
    <SafeAreaView edges={["top"]} style={{ flex: 1, backgroundColor: colors.canvas }}>
      <TaskThreadScreen
        taskId={typeof taskId === "string" ? taskId : ""}
        onOpenApproval={(actionId) => router.push(`/approval?actionId=${encodeURIComponent(actionId)}`)}
        onOpenSettings={() => router.push("/connect")}
      />
    </SafeAreaView>
  );
}
