# ADR-011: Attachments in S3 with pre-signed URLs

- Status: Accepted
- Date: 2021-08-10
- Deciders: Rafael Lima (CTO), Thiago Fonseca, Juliana Prado
- Relations:
  - depends on [ADR-010](ADR-010-move-production-to-aws-managed-services.md)

## Context and Problem Statement

Exams and documents uploaded by reception were stored on the server's local disk (the `anexos` disk in `config/filesystems.php`, under the app storage folder) and downloaded through Laravel after a login check (`docs/ARQUITETURA.md`, "Anexos"). On 2021-08-09 Thiago added a second application instance behind the load balancer. The next morning Clínica Movimento reported that "o anexo sumiu": an exam uploaded that morning returned 404, and Marcos could reproduce it only intermittently. Juliana explained that the upload landed on one instance and the download on the other. The second instance was removed until a fix. Where should attachments live so that any instance can serve them?

## Decision Drivers

- Any application instance must be able to read any attachment.
- Health documents must never be publicly reachable.

## Considered Options

1. Amazon S3, with downloads through short-lived pre-signed URLs.
2. Needs Input: no alternative (shared file system, sticky sessions, serving through the app from S3) is recorded. Removing the second instance was only the stop-gap.

## Decision Outcome

Chosen option: **1, S3 with pre-signed URLs**. Rafael, 2021-08-10 11:05: "anexos vão pro S3. download por URL pré-assinada (`temporaryUrl`), expirando em poucos minutos. o arquivo nunca fica público". Thiago created the bucket with public access blocked and encryption, plus a role that lets the application only put and get. He also added a local S3 service to the dev compose and a command that copied the existing files and updated their paths. Juliana wrote the upload and download code.

About 41 thousand files were copied, and the local copies were deleted on 2021-08-19 after counts were checked. At HEAD `app/Anexos/ArmazenamentoAnexos.php` writes to the `s3` disk under tenants/<tenant>/agendamentos/<id>/ and issues URLs valid for 10 minutes.

### Consequences

#### Positive

- Uploads and downloads work on any instance. Marcos tested by alternating instances on 2021-08-18.
- Files are never public. Access is limited in time and by the app role.

#### Negative

- The browser now fetches the file directly from S3 with a URL valid for a few minutes. Whoever holds the URL can download it until it expires (10 minutes at HEAD).
- Development needs a local S3 stand-in. It was MinIO first and is s3mock at HEAD (`23ac85a`).
- The content-type had to be set explicitly on upload (`6ac7756`).

## Needs Input

- Whether alternatives such as a shared file system were considered.

## Evidence

- `contexto/slack/arquitetura.md`, 2021-08-10 09:12–11:13 (problem and decision); 2021-08-12 (bucket, role, migration command); 2021-08-18 and 2021-08-19 (done, local files deleted).
- `docs/ARQUITETURA.md`, "Anexos" (the previous local disk).
- `72295a3` (2021-08-10) "feat: disco s3 e serviço s3 local no compose": `docker-compose.yml`, `composer.json`.
- `1eec607` (2021-08-11) "feat: anexos no s3 com url temporária": `app/Anexos/ArmazenamentoAnexos.php`, `config/filesystems.php`, `app/Http/Controllers/AnexoController.php`.
- `220dd2e` (2021-08-12) adds `app/Console/Commands/MigrarAnexosParaS3.php`; removed after use by `d7a7363` (2022-08-09).
