#!/usr/bin/env python3
"""
Al-Farasha v0.1.0
Metamorphic Pentesting Agent

Lifecycle Stages: Worm -> Chrysalis -> Butterfly

WARNING: For educational and authorized security testing only.
"""

from __future__ import annotations
import sys
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Optional


class LifecycleStage(Enum):
    DORMANT   = "Dormant"
    WORM      = "Worm"
    CHRYSALIS = "Chrysalis"
    BUTTERFLY = "Butterfly"
    DECEASED  = "Deceased"


@dataclass
class Vulnerability:
    name: str
    severity: str = "Medium"
    poc_ready: bool = False
    details: Optional[str] = None
    
    def __str__(self) -> str:
        return f"{self.name} [PoC {'Ready' if self.poc_ready else 'Not Ready'}]"


@dataclass
class AgentConfig:
    target: str
    verbose: bool = True
    auto_destruct: bool = True


class AgentLogger:
    
    STAGE_PREFIXES = {
        LifecycleStage.WORM:      "[Worm]",
        LifecycleStage.CHRYSALIS: "[Chrysalis]",
        LifecycleStage.BUTTERFLY: "[Butterfly]",
    }
    
    def __init__(self, config: AgentConfig):
        self.config = config
        logging.basicConfig(
            level=logging.INFO if config.verbose else logging.WARNING,
            format="%(message)s",
            handlers=[logging.StreamHandler(sys.stdout)]
        )
    
    def log(self, stage: LifecycleStage, message: str) -> None:
        prefix = self.STAGE_PREFIXES.get(stage, "[?]")
        logging.info(f"{prefix} {message}")


class BaseStage(ABC):
    
    def __init__(self, config: AgentConfig, logger: AgentLogger):
        self.config = config
        self.logger = logger
        self.stage = LifecycleStage.DORMANT
    
    @abstractmethod
    def execute(self) -> bool:
        ...
    
    def _handle_error(self, error: Exception, context: str = "") -> bool:
        logging.error(f"[FAIL] {self.stage.value}: {context} - {error}")
        return False


class Worm(BaseStage):
    
    def __init__(self, config: AgentConfig, logger: AgentLogger):
        super().__init__(config, logger)
        self.stage = LifecycleStage.WORM
        self._access_granted = False
    
    def execute(self) -> bool:
        try:
            self.logger.log(self.stage, f"Infiltrating: {self.config.target}")
            
            if not self._stealth_scan():
                return self._handle_error(Exception("Scan failed"), "scan")
            
            if not self._breach():
                return self._handle_error(Exception("Breach failed"), "breach")
            
            self._access_granted = True
            self.logger.log(self.stage, "Infiltration successful.")
            return True
            
        except Exception as e:
            return self._handle_error(e, "execution")
    
    def _stealth_scan(self) -> bool:
        self.logger.log(self.stage, "Stealth scanning ports...")
        self.logger.log(self.stage, "Port 22 open. Proceeding.")
        return True
    
    def _breach(self) -> bool:
        self.logger.log(self.stage, "Bypassing authentication...")
        self.logger.log(self.stage, "Access granted.")
        return True
    
    @property
    def has_access(self) -> bool:
        return self._access_granted


class Chrysalis(BaseStage):
    
    def __init__(self, config: AgentConfig, logger: AgentLogger):
        super().__init__(config, logger)
        self.stage = LifecycleStage.CHRYSALIS
        self._vulns: list[Vulnerability] = []
    
    def execute(self) -> bool:
        try:
            self.logger.log(self.stage, "Analyzing environment...")
            self._analyze()
            self._harden()
            self._build_payload()
            self.logger.log(self.stage, f"Found {len(self._vulns)} vulnerabilities.")
            return True
        except Exception as e:
            return self._handle_error(e, "execution")
    
    def _analyze(self) -> None:
        self.logger.log(self.stage, "Scanning services...")
        self._vulns = [
            Vulnerability("SQL Injection at /login", "High", True),
            Vulnerability("File Upload Bypass at /upload", "Critical", True),
        ]
    
    def _harden(self) -> None:
        self.logger.log(self.stage, "Locking entry point...")
    
    def _build_payload(self) -> None:
        self.logger.log(self.stage, "Building butterfly payload...")
    
    @property
    def vulnerabilities(self) -> list[Vulnerability]:
        return self._vulns


class Butterfly(BaseStage):
    
    def __init__(self, config: AgentConfig, logger: AgentLogger, vulns: list[Vulnerability]):
        super().__init__(config, logger)
        self.stage = LifecycleStage.BUTTERFLY
        self.vulns = vulns
    
    def execute(self) -> bool:
        try:
            self._report()
            if self.config.auto_destruct:
                self._destruct()
            return True
        except Exception as e:
            return self._handle_error(e, "execution")
    
    def _report(self) -> None:
        if not self.vulns:
            self.logger.log(self.stage, "No vulnerabilities found.")
            return
        
        self.logger.log(self.stage, "=" * 40)
        self.logger.log(self.stage, "   AL-FARASHA FINAL REPORT")
        self.logger.log(self.stage, "=" * 40)
        
        for i, v in enumerate(self.vulns, 1):
            self.logger.log(self.stage, f"  {i}. {v.name} | {v.severity} | PoC: {'YES' if v.poc_ready else 'NO'}")
        
        self.logger.log(self.stage, f"\nTotal: {len(self.vulns)} vulnerabilities.")
    
    def _destruct(self) -> None:
        self.logger.log(self.stage, "Self-destruct initiated. Vanishing...")
        self.stage = LifecycleStage.DECEASED


class AlFarasha:
    
    def __init__(self, target: str, verbose: bool = True):
        self.config = AgentConfig(target=target, verbose=verbose)
        self.logger = AgentLogger(self.config)
    
    def launch(self) -> bool:
        print("=" * 40)
        print("   Al-Farasha v0.1.0")
        print("   Metamorphic Pentesting Agent")
        print("=" * 40)
        print()
        
        try:
            worm = Worm(self.config, self.logger)
            if not worm.execute():
                return False
            
            chrysalis = Chrysalis(self.config, self.logger)
            if not chrysalis.execute():
                return False
            
            butterfly = Butterfly(self.config, self.logger, chrysalis.vulnerabilities)
            if not butterfly.execute():
                return False
            
            return True
            
        except KeyboardInterrupt:
            print("\n[ABORT] Interrupted.")
            return False
        except Exception as e:
            print(f"\n[FAIL] {e}")
            return False


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "192.168.1.10"
    app = AlFarasha(target=target)
    success = app.launch()
    sys.exit(0 if success else 1)
