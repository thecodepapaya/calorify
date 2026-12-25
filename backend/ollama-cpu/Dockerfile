# CPU-only ollama: the official image minus its bundled CUDA/JetPack GPU libraries.
# Flattened into one layer so the removed files don't linger in a lower layer.
ARG OLLAMA_TAG=latest
FROM ollama/ollama:${OLLAMA_TAG} AS full
RUN rm -rf /usr/lib/ollama/cuda_* /usr/lib/ollama/rocm* /usr/lib/ollama/vulkan*

FROM scratch
COPY --from=full / /
ENV PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    OLLAMA_HOST=0.0.0.0:11434
EXPOSE 11434
ENTRYPOINT ["/bin/ollama"]
CMD ["serve"]
