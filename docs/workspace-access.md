# Manage workspace access

Open **Administration → People and applications** with your C0 administrator account.
The table groups each person with their application requests and connections.
People with pending requests appear first. Self-service Read discovery is enabled whenever the configured authenticated HTTPS endpoint is available. Use **Next people** or **More
applications** when the table has another page.

| Columns | Meaning |
| --- | --- |
| Username and Full name | Verified sign-in profile. Names are labels, not permission checks. |
| Read, Write, Manage on a person | Their current workspace permissions. |
| Requested on an application request | What the application is asking permission to request. This is not effective access. |
| Consented on a connection | Permissions the user explicitly gave that connection. |
| Effective on a connection | Current workspace role and consent both allow the operation. Protected-space grants still apply. |
| Status | User access, application approval/consent, or locally observed connection state. |
| Details | Technical identifiers, exact callbacks/scopes, revisions and timestamps. No credentials. |

New users verified by the configured sign-in provider receive **Read** access to
Shared. A persistent administrator block takes precedence over this default.
Other spaces can allow Read for all signed-in users or require explicit grants. Editing still requires an explicit grant and sufficient workspace permissions. **Manage**
gives administration and implicit access to every space.

## Change a person's permissions

Choose **Change permissions** and select a preset.

| Preset | Core role | Permissions |
| --- | --- | --- |
| Read | Reader | Read |
| Read and write | Editor | Read, Write |
| Read, write and manage | Admin | Read, Write, Manage |

Choose one cumulative access level. The selector and saved person summary use
the same labels. Application consent permissions remain independent selections.

Before saving, plan for interruptions to the person's automations. Promoting or
demoting someone revokes all of their personal API keys, even for spaces they
can still access. The change also disconnects all of their application
connections.

If someone else changes permissions while you are editing, refresh and review
the new state. Choose **Save** to apply the change. An unchanged save leaves
keys and connections in place.

After the change, the person must sign in and consent again to reconnect their
applications. The key owner should [create replacement keys](api-keys.md) for
the spaces and permissions they still have. Ask them to update the secret in
each affected workflow and read known content in the intended space with each
replacement key.

The configured owner is labelled **Owner** and cannot be blocked or changed
here. Owner selection stays in NS8 Settings.

## Approve or decline a request

Validated new HTTPS metadata clients can connect for Read after company sign-in and explicit user consent, without administrator approval. The connection can read every space its user can read. Disabled clients and identities requiring a metadata review remain unavailable. Additional application permissions need administrator approval. **Needs application approval** applies to requests that cannot use self-service Read. **Needs additional application permissions** means its
request exceeds the approved permission ceiling. Choose **Approve** to review
the verified name, origin, callback and permissions. New Write and Manage
permissions are not selected automatically. Existing approved permissions are
preserved by this request shortcut.

The registry can hold 64 applications. At capacity, a new self-service Read
registration receives HTTP `409` with `oauth_client_limit`. The browser asks
the user to contact an administrator. The connection request remains valid
until its original expiry, so the user can retry if capacity becomes available.
Existing registered applications can continue connecting within their approved
permissions.

Application approval applies to that exact application for every user. Updating
an existing approval disconnects its existing connections; review that warning
before saving. A security-relevant metadata change can stop old connections as soon as it is observed during review, following the existing application-approval policy. Approval never changes the requester's role or a connection's
consented scopes. If a Reader needs Write, use the separate **Change
permissions** action. The person must still continue connecting and explicitly
consent. **Waiting for user consent** is not an active connection.

**Decline** cancels only the selected pending request. It does not block the
person, disable the application or disconnect an existing connection. The person
can start a new request. Requests expire after five minutes, so an expired or
already handled request requires a refresh. Declined requests disappear from
the active table rather than becoming a permanent history ledger.

## Disconnect a connection or block a user

**Disconnect application connection** stops only that selected connection's
access and renewal. It preserves the user's role, other connections, approved
applications and protected-space grants. The user can connect and consent again.

**Block user** persistently denies all C0 access and disconnects that user's
connections. Repeated sign-in and application restart cannot restore admission.
Choose **Unblock user** and explicitly select a role to admit them again. Old
credentials remain invalid; unblocking does not restore their old connections.
Existing stored protected-space grants keep their policy and remain capped by
the person's current workspace role.

A **Connected** row reports locally saved authority, not a live provider health
check. **Connected · renewal needed** means its saved provider verification is
stale and the client needs to renew; this alone does not mean another login is
required. **Needs reconnect** means locally observed authority is expired or
invalid. Refresh the table after an uncertain operation before trying again.
Disconnected or expired records may disappear during normal cleanup; this page
does not claim a durable connection history.

## Register a public OAuth client

1. Open **Administration → Technical clients** and select **Register client**.
2. Set **Registration method** to **Manual registration**. Enter the application's **Name** and paste each exact **Callback** URL on its own line. Use HTTPS for a web callback. A local helper can use HTTP on a loopback address, for example `http://127.0.0.1:8767/callback`.
3. Select the permissions the application needs. **Read** is `c0:read`, **Write** is `c0:write`, and **Manage** is `c0:admin`. The checkboxes are independent. Select **Register client** in the registration form.
4. Copy the **Public client ID** from the registration receipt into the application's setup. The client card also shows this ID alongside its callbacks and permission ceiling. Start the OAuth flow from the application and [review its permissions and background access](byoa.md#sign-in-and-choose-permissions).

Use **HTTPS client metadata** when the application supplies a verified metadata URL. That URL is its public client ID. The **Approve application** button on an existing card opens that application's approval form. To create a separate client, use **Register client** at the top of the page.

## Other administration

**Disable application for everyone** is explicitly global: it stops all of that
application's connections, without blocking its users. Enabling it later permits
fresh consent and does not revive old credentials. Manually approved UUID clients
remain independent of self-service metadata clients.

Use **Spaces** for space-specific grants and **Background work** for
jobs and schedules. The **People and applications** page does not load background tasks. The **Skip to content**
link keeps you on the current page and preserves the selected space.
A user's **Account → Your connected apps** still manages their own connections.

The supported legacy NS8 URL offers first-party people and permission management.
For assistant connections, use the MCP URL shown by **Use with AI** on the
configured application hostname.

## Space audiences

Use **Administration → Spaces** to choose **All signed-in users** or **Selected people**. The first grants baseline Read for the whole space, including sources, originals and attachments, to current and future admitted users. Individual grants add permissions; removing a grant does not remove baseline Read. Existing protected spaces remain restricted after migration. Shared retains its existing role policy. Restricting an audience disconnects affected connections and revokes their API keys; reopening the space does not revive those credentials.

Personal spaces have a fixed access policy. In other protected spaces, each person's workspace role caps the grant options. Administrators can remove a stored grant after a person's workspace role is removed.

Client discovery has no installation switch. Upgrading or restoring an old disabled installation enables self-service Read; explicit account blocks and disabled applications remain enforced. Applications requesting Read alongside Write or Manage can proceed with Read, then obtain additional permissions through the existing administrator workflow and fresh consent.
