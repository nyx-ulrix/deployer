import { useEffect, useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useSearchParams } from "react-router-dom";
import { ExternalLink, Unlink } from "lucide-react";
import { errorMessage } from "../../api/client";
import { api, qk } from "../../api/endpoints";
import { useCurrentUser } from "../../auth/auth-context";
import { GitHubIcon } from "../../components/layout/Brand";
import { Button } from "../../components/ui/Button";
import { ConfirmDialog } from "../../components/ui/ConfirmDialog";
import { Card } from "../../components/ui/States";
import { useToast } from "../../components/ui/toast-context";

const ERRORS: Record<string, string> = {
  github_app_state_invalid: "That setup link expired or was already used. Start again.",
  github_app_code_invalid: "GitHub didn't send a setup code. Start again.",
  forbidden: "Only the instance owner can set up the GitHub App.",
  github_error: "GitHub couldn't finish creating the App. Start again.",
};

/** GitHub's "create an App from this manifest" page takes a form POST, so the browser submits one. */
function postManifest(url: string, manifest: string) {
  const form = document.createElement("form");
  form.method = "post";
  form.action = url;
  const input = document.createElement("input");
  input.type = "hidden";
  input.name = "manifest";
  input.value = manifest;
  form.appendChild(input);
  document.body.appendChild(form);
  form.submit();
}

/** Account settings, instance owner only: docs/DEPLOYMENTS.md "GitHub App". */
export function GitHubAppCard() {
  const user = useCurrentUser();
  if (!user.is_instance_owner) return null;
  return <OwnerGitHubAppCard />;
}

function OwnerGitHubAppCard() {
  const toast = useToast();
  const queryClient = useQueryClient();
  const [params, setParams] = useSearchParams();
  const handled = useRef(false);
  const [confirming, setConfirming] = useState(false);
  const status = useQuery({ queryKey: qk.githubApp, queryFn: api.githubApp.status });

  // Back from GitHub: ?github_app=installed (after choosing repositories) or ?github_app_error=<code>.
  useEffect(() => {
    if (handled.current) return;
    const done = params.get("github_app");
    const error = params.get("github_app_error");
    if (!done && !error) return;
    handled.current = true;
    if (done) toast.success("Deployer can now read the repositories you chose.", "GitHub App installed");
    if (error) toast.error(ERRORS[error] ?? error, "Couldn't set up the GitHub App");
    void queryClient.invalidateQueries({ queryKey: qk.githubApp });
    void queryClient.invalidateQueries({ queryKey: qk.github });
    const next = new URLSearchParams(params);
    for (const key of ["github_app", "github_app_error", "installation_id", "setup_action"]) next.delete(key);
    setParams(next, { replace: true });
  }, [params, setParams, toast, queryClient]);

  const start = useMutation({
    mutationFn: api.githubApp.manifest,
    onSuccess: ({ post_url, manifest }) => postManifest(post_url, manifest),
    onError: (e) => toast.error(errorMessage(e), "Couldn't start the GitHub App setup"),
  });
  const forget = useMutation({
    mutationFn: api.githubApp.forget,
    onSuccess: (r) => {
      setConfirming(false);
      void queryClient.invalidateQueries({ queryKey: qk.githubApp });
      void queryClient.invalidateQueries({ queryKey: qk.github });
      toast.success(r.message, "GitHub App removed");
    },
    onError: (e) => toast.error(errorMessage(e), "Couldn't remove the GitHub App"),
  });

  const s = status.data;
  return (
    <Card
      title="GitHub App"
      description="Deploy private repositories without storing a token: for each download Deployer gets a key that only reads that one repository and expires after an hour."
    >
      {!s ? (
        <p className="text-sm text-muted">{status.isError ? errorMessage(status.error) : "Checking…"}</p>
      ) : !s.configured ? (
        <div className="space-y-3 text-sm">
          <p>
            Two clicks on GitHub: create the App Deployer fills in for you, then choose which repositories it may read.
            Pushes to those repositories deploy on their own, with no webhook to add.
          </p>
          <Button
            variant="primary"
            icon={<GitHubIcon className="size-4" />}
            loading={start.isPending || start.isSuccess}
            onClick={() => start.mutate()}
          >
            Set up GitHub App
          </Button>
        </div>
      ) : (
        <div className="space-y-3 text-sm">
          <p>
            <span className="font-medium">{s.name ?? s.slug}</span>
            {s.error
              ? ` — ${s.error}`
              : s.installations.length === 0
                ? " is created but not installed yet: choose the repositories it may read."
                : ""}
          </p>
          {s.installations.length > 0 && (
            <ul className="space-y-1">
              {s.installations.map((i) => (
                <li key={i.id}>
                  {i.account ?? "An account"}:{" "}
                  {i.suspended
                    ? "suspended on GitHub"
                    : i.repository_selection === "all"
                      ? "all repositories"
                      : "the repositories you chose"}
                </li>
              ))}
            </ul>
          )}
          <div className="flex flex-wrap gap-2">
            <Button
              size="sm"
              variant={s.installations.length === 0 ? "primary" : "secondary"}
              icon={<ExternalLink className="size-3.5" />}
              onClick={() => window.location.assign(s.install_url)}
            >
              {s.installations.length === 0 ? "Choose repositories" : "Change repositories"}
            </Button>
            <Button size="sm" variant="outline-danger" icon={<Unlink className="size-3.5" />} onClick={() => setConfirming(true)}>
              Remove
            </Button>
          </div>
        </div>
      )}
      {confirming && (
        <ConfirmDialog
          open
          onClose={() => setConfirming(false)}
          onConfirm={() => forget.mutate()}
          loading={forget.isPending}
          title="Remove the GitHub App?"
          description="Deployer forgets the App's key. Apps that cloned through it use your GitHub connection or their own token instead, and pushes stop deploying through it. Delete the App on GitHub too."
          confirmLabel="Remove"
        />
      )}
    </Card>
  );
}
