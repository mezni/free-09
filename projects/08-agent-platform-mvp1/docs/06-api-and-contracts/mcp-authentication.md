
# MCP Authentication and Actor Context

## Purpose

The MCP Gateway does not accept identity information from tool arguments.
It resolves the caller through a trusted authentication boundary and maps
the resulting identity to the platform ActorContext.

## Authentication paths

### Development STDIO

DevelopmentActorResolver resolves a subject configured by the trusted
process environment.

It is permitted only when the application environment is `development`.
It does not authenticate a person and must not be used as a production
authentication mechanism.

### Streamable HTTP

VerifiedTokenActorResolver consumes the access token provided by the
MCP SDK authentication context.

The SDK authentication middleware must validate the token before a tool
handler executes.

The resolver requires a non-empty token subject and resolves it through
IdentityService.

The OAuth authorization server is external to the Agent Platform.
Entra ID is the intended enterprise identity provider.

## Identity resolution

The resolution sequence is:

1. Authenticate the request.
2. Extract the trusted subject.
3. Resolve the subject through IdentityService.
4. Reject unknown or disabled identities.
5. Convert IdentityContext to ActorContext.
6. Enforce team permissions through AuthorizationService.

## Security requirements

- Never accept user, tenant or subject identifiers as tool arguments.
- Never trust arbitrary HTTP headers as authenticated identity.
- Never use OAuth client_id as a replacement for user subject.
- Never expose privileged access tokens to agent execution.
- Resolve permissions from platform identity configuration.
- Deny access when identity resolution fails.
- Do not use DevelopmentActorResolver outside development.

## Scope

This implementation establishes the actor-resolution boundary.

Production JWT verification, OIDC discovery, JWKS validation,
token issuer/audience configuration and Entra ID integration
must be configured and tested before exposing Streamable HTTP
in a production environment.

